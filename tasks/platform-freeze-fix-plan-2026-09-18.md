# Platform freeze 2026-09-18 - fix plan (leg F2)

```
STATUS: in progress
LAST UPDATED: the INSTRUMENT is fixed and proven; the PLAN below this block is still leg F2's text
  as committed at 76730862. tasks/platform-freeze-find-count.py now filters "contained in an
  earlier fence" by document POSITION (H4) and prints a per-FIND eol column (DF9). Proven both
  ways against a planted FIND whose body appears only in a LATER fence: the pre-fix predicate
  reported "1 earlier plan block(s) contain it" and exited 0 (false clean), the fixed one reports
  0 and exits 1. Plant removed; the instrument is back to rows=43, not_resolved=0, exit 0.
  Measurements banked: the GC/ES calendar probe, public.active_contract (unchanged), the ESU6/NQU6
  consumer enumeration, the CRLF census (16 of 18 targets CRLF), the CRLF gate's pass/fail bytes.
  LANDED in the plan: the CONTRACT (deliverables renumbered 1-14, C4 gone, three new anti-goals,
  the 13-file check), "Read this first" (phase C row, the landmine, a new gold paragraph), W5 and
  W7, seven new Premises rows in Phase B and two in Phase C, seven in "Reasons for NOT doing work",
  the OPEN list (HISTORY_PLANT demoted to a note), DP9/DP10 reworded, DP13-DP16 added, and Gate 0.
  LANDED in the Steps: A3 (the mount check, the two-file recreate, the second Dnnn row), B4 (H11's
  43 ms grep), B5 (eight arms, red re-proven in a scratch worktree at 7 failed / 1 passed / 106
  deselected in 0.68s), B6 (DF8's move above the override return, DF10's second gauge and narrowed
  except, sustain 0, a 13-row mutation table).
  NOT yet written: the phase C rewrite (DF6/DP15), the phase C runbook, phase D's H15 and H17, the
  "Risks / escalation" recount, the "Anchor check" re-run, the disposition table, open question 4.
TOOLS: leg F4 ran the D484 three-part probe at 2026-09-19. Bash ALIVE: unique file
  probe-f4-9k3m.txt, content "probe-f4-9k3m-20260919-a7x2" read back by PowerShell, plus
  `git rev-parse HEAD` -> 6a137f5ec241f0bdd634f8cd0865037017d335a6 (impossible-empty stdout).
  PowerShell ALIVE: same HEAD, plus `git worktree list`. Every measurement in leg F4 is taken
  from PowerShell or a local `python` under PYTHONPATH=src.
  Leg F2's probe, for the record: PowerShell and Bash both answered at 2026-09-18T21:1xZ at HEAD
  fcd7286c.
DECIDED: DP1 to DP12 below are locked except where a leg F3 ruling supersedes one, and each
  supersession is written into the decision it changes. DF1 to DF10 in
  tasks/platform-freeze-2026-09-18.md are binding inputs and are not re-opened. The CONTRACT
  block is deliberately undated: the operator dates it before the first implementation commit.
OPEN: DF6 is the only ruling not yet applied. Next: rewrite phase C per DP15 - delete step C4,
  renumber C5 to C3, fold the two rewritten index-symbol tests into C1's REPLACE, strip every
  assertion that rolls onto GCV6, fix H8's red counts, fold H10's CONTRACT_SOURCE_DEADLINE arm
  into C2 - then re-prove C1's red in the scratch worktree at
  <scratchpad>/wt-f4b5 (detached at 6a137f5e; `git worktree list` must return to 12 entries when
  leg F4 finishes). Then phase D (H15, H17), the "Risks / escalation" recount, the "Anchor check"
  re-run, the "## Review round 1, disposition" table, and open question 4's answer.
```

## CONTRACT

**FROZEN:** YYYY-MM-DD

Deliverables, in the shipping order DF5 fixes. Each phase is independent: A must not wait for B.

**Phase A - restore ES and NQ (no source change).**

1. `docker-compose.yml` declares `RITHMIC_CONTRACT_OVERRIDE: "ESZ6:CME"` in the `booksmart-es`
   service and `"NQZ6:CME"` in `booksmart-nq`, each carrying a comment that names it a stopgap, its
   owner, and its removal trigger.
2. `tests/test_compose_rollout_flags.py` refuses a product service whose
   `RITHMIC_CONTRACT_OVERRIDE` is not a well-formed `SYMBOL:EXCHANGE`, and refuses a pin whose
   exchange does not match the product's own.
3. A runbook in this file that an operator can follow to apply A1 with a targeted recreate of those
   two services, with the pre-checks, the post-checks, and the removal hazard written out.

**Phase B - make expiry loud on all three products (DF2).**

4. `ContractCalendar.roll_start(contract)` and `days_until_roll_for(contract, as_of)`: the roll
   window of a NAMED contract, not of the calendar's own front month.
5. `ActiveInstrumentInfo` carries `days_to_expiry`, and `days_until_roll` is re-anchored on the
   served contract. The boot line prints the served contract, its expiry, and both numbers.
6. `ActiveInstrumentProvider` records the most recent `push_disagrees_with_confirmed`.
7. `MonitoringService` publishes `contract.days_to_expiry` and `contract.push_disagreement` every
   cycle, with a CRITICAL threshold rule on the first and a WARNING on the second, and
   `_evaluate_thresholds` honours a per-rule `cooldown`.

**Phase C - a durable roll (DF3).**

8. `RollGate` rolls on a calendar deadline as well as on a volume crossover, on the products whose
   calendar months are all real roll targets. **GC is excluded** (DP9).
9. A runbook to arm the gate on ES and NQ, remove the **ES and NQ** phase A pins, and retire the
   stale `public.active_contract` rows in the same window. **GC's pin is not removed by this plan.**

**Phase D - instrument the GC churn (DF4).**

10. The WebSocket server logs every disconnect once, with close code, reason, `wasClean`, connection
    duration, and frames sent.
11. The browser worker reports the close code, reason and `wasClean` instead of discarding them.
12. A `longtask` PerformanceObserver reports main-thread stalls.
13. `scripts/ws_churn_sampler.ps1` samples the host while the dashboard is open.
14. A Monday 2026-09-21 runbook for the operator.

**Checks that decide done.**

- This one, which is the dispatching session's and not the implementer's, because it runs past
  Cline's 30,000 ms ceiling. Thirteen files: the five the plan edits, and the eight that already
  assert on these surfaces and must not regress (H14).

  ```
  PYTHONPATH=src python -m pytest -q tests/test_compose_rollout_flags.py tests/test_contract_calendar.py tests/test_active_instrument_routing.py tests/test_monitoring.py tests/test_roll_gate.py tests/test_contract_state.py tests/test_monitoring_db_threshold.py tests/test_tape_persistence_guard.py tests/integration/test_monitoring_thresholds.py tests/integration/test_monitoring_feed_staleness.py tests/integration/test_monitoring_bridge_heartbeat_age.py tests/integration/test_monitoring_bridge_feed_age.py tests/integration/test_wp8_boot_smoke.py
  ```

  It passes, and each step's own named test passed red before it passed green.
- `python -m ruff check --no-cache src scripts tests` is clean.
- `cd frontend; npx tsc -b` is clean and `npx vitest run src/services/ws` passes.
- Every FIND block in this plan matches its target exactly once at the commit it is applied to,
  proved by `python tasks/platform-freeze-find-count.py` printing `not_resolved=0`.
- Every mutation listed in a step's mutation table is applied, kills the named test, and is reverted.
- The Cline CRLF gate at the top of the Steps section was run and its bytes read back, before the
  first implementation leg was dispatched (DF9).

**Anti-goals.**

- No `deploy.ps1` run for phase A. No rebuild, no image push, no whole-stack `up -d`, no caddy
  recreate, no `frontend/dist` build.
- No `.env.prod` read, write or `sed`. The pin goes in `docker-compose.yml`, where it is visible in
  git and takes effect on a recreate rather than lying dormant.
- No edit under `config/` or `skills/` in any phase.
- No second Rithmic path in Python, and no change to `BaseFeed` or `BaseOptionsFeed`.
- No replay bound, no backoff change and no reconnect-policy change in phase D. Phase D measures.
- No test that goes red as a date passes. The expiry tripwire is the phase B alert, not the suite.
- No `Dnnn` allocated by the implementer. The rows are allocated by whoever applies A3 and C3.
- **No durable GC roll.** A liquid-month list for gold, and the measured date its volume actually
  crosses from December to February, are out of scope. GC keeps its pin, re-cut by hand when B6
  pages. Whoever applies phase A writes the `docs/work-inventory.md` row with a trigger date of
  **2026-11-13** (DF7).
- **No test in this plan asserts a roll onto `GCV6`**, or onto any gold month the repo calendar
  names but liquidity does not (DF6). Phase C's roll tests are written on ES and NQ.
- No tolerance of an unusable history replay anywhere in the roll gate. A gate that cannot read the
  volume evidence stands down (DF6).

## Read this first

The plan is four phases that ship separately. Nothing here is applied: the operator decides.

| phase | what it does | what it takes effect on | what the operator must do |
|---|---|---|---|
| **A** | Pins ES to `ESZ6:CME` and NQ to `NQZ6:CME` in `docker-compose.yml`, the same mechanism GC has run on since 2026-08-03. Adds a compose test. No source change. | A **targeted recreate of `booksmart-es` and `booksmart-nq` only**. A compose `environment:` value is read at container CREATE, so nothing happens until then, and a restart is not enough. | Decide whether to recreate over the weekend. Allocate one `Dnnn` for the stopgap at apply time. Nothing else. |
| **B** | Makes the served contract's expiry visible: in the boot line, as two metrics, as a CRITICAL page under five days, and as a WARNING when the bridge disagrees with what is confirmed. GC included. | A **rebuild and a full deploy**, because it is source. Nothing is live until then. | Approve the five-day threshold and the six-hour alert cooldown. Nothing else. |
| **C** | Gives ES and NQ a roll that does not need a human: the calendar sets a deadline the volume gate cannot miss. Then the ES and NQ pins come off. GC is not in phase C and its pin stays. | A rebuild and a full deploy, then a second, separate operator action to arm the gate and remove those two pins. | One decision: the order of the ES and NQ pin removal, which has a landmine, written out in C3. GC's exclusion is already decided and measured (DP9). |
| **D** | Measures the GC chart churn. Four instruments and a runbook. It fixes nothing on purpose. | Server and client instruments need a rebuild and a deploy; the sampler script and the runbook need neither. | Run the Monday runbook with the dashboard open, then read the numbers before anyone proposes a fix. |

**What is actually broken, in one paragraph.** ES and NQ were serving `ESU6` and `NQU6`, which
stopped trading at the third-Friday open on 2026-09-18, and the last live minute bar for either is
`13:28Z`. Nothing could move them: the persisted `confirmed` contract outranks the calendar, the
roll gate is disabled on both, the bridge's front-month push has been observability-only since D9,
and no override was set. The calendar had been saying "roll" since 2026-09-11 and nobody asked it.

**The one number worth carrying out of the investigation.** The boot line has been reporting
`days_until_roll=84` for a contract that expired that morning. It is not a rounding error: the field
is computed about the calendar's front month and never about the contract being served, so a product
serving a dead contract reads exactly like a healthy one. Phase B is that field.

**What phase A costs.** Nothing is cleared and nothing is contaminated - every per-instrument table
is keyed by instrument and simply has no `ESZ6` or `NQZ6` row yet. The price is warm-up: on the
recreate the products fetch history for the new contract about 90 seconds in, write their first live
minute bar about five minutes in, and rebuild the volume profile, key levels and heatmap from an
empty start. Detectors that need a session of tape need a session of tape.

**The landmine, stated once here because it is the thing most likely to repeat this outage.** The
boot seed short-circuits on an override without reading or writing `public.active_contract`. That
table still holds `ES -> ESU6:CME` and `NQ -> NQU6:CME` (re-measured 2026-09-19, unchanged). While
a pin is set those rows are inert. The moment a pin is removed they answer again, and they name the
dead contract. **Removing a pin without first retiring that row re-creates the outage.** That is why
it is step C3 and not a footnote.

**Gold is a separate case and the plan deliberately does not solve it.** GC's pin is `GCZ6:COMEX`.
The repo's gold calendar is roll-style, so it moves a month before the exchange does, and the
months it names are not all liquid: its next contract after `GCQ6` is `GCV6`, a month gold barely
trades. That is why phase C excludes GC, why no test here rolls onto `GCV6`, and why the plan never
tells the operator to remove GC's pin. What GC gets instead is phase B: when the served contract is
within five days of the repo calendar's expiry date, monitoring pages, and a human re-cuts the pin
to the next liquid month. For `GCZ6` that page is due about **2026-11-20**. A durable gold roll is
an anti-goal here and becomes a `docs/work-inventory.md` row with a **2026-11-13** trigger.

## Working notes

Each finding carries the command or the `file:line` that established it. Ruled-out options are
kept with their reason, because without the reason the next run re-proposes them.

### W1. The override outranks everything, and the seed deliberately never writes it down (mechanism)

`ActiveInstrumentProvider._resolve_sync` (`src/booksmart/core/active_instrument.py:526-550`) is
five tiers: **1 override**, 1b confirmed, 2 bridge push, 4 env, 5 calendar.
`seed_active_contract` (`src/booksmart/core/contract_state.py:196-203`) short-circuits on
`provider.contract_override`: it primes `_last_instrument` to the pin and **returns without
reading or writing `public.active_contract`**. So a pin needs no state clearing to take effect,
and it leaves whatever is in that table untouched.

### W2. The stale persisted rows exist, and they are a landmine for the pin's REMOVAL (measured)

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart \
  -d booksmart -c "select root_symbol, instrument, source, confirmed_at from public.active_contract order by root_symbol;"

 root_symbol | instrument |  source  |         confirmed_at
-------------+------------+----------+-------------------------------
 ES          | ESU6:CME   | resolved | 2026-08-19 01:25:09.708044+00
 NQ          | NQU6:CME   | resolved | 2026-08-19 01:25:09.708043+00
(2 rows)
```

Run 2026-09-18. **GC has no row at all**, which is W1 in the data: GC has run on a pin since
2026-08-03 and the seed has therefore never persisted anything for it.

The consequence is the part that matters for the plan. While the pin is set, the ES and NQ rows
are inert, because tier 1 sits ahead of tier 1b. The moment the pin is **removed** they answer
again, and they say `ESU6:CME` and `NQU6:CME`, which is the dead contract. So removing the pin
without first moving or deleting that row re-creates the outage. Any step that removes a pin owns
that row.

### W3. The ES and NQ calendars already knew the roll, a week before the outage (measured)

```
$env:PYTHONPATH="src"; python -c "... cal.get_front_month(d) / cal.should_roll(d) ..."

ES 2026-09-09 front= ESU6 should_roll= False days_until_roll= 2
ES 2026-09-10 front= ESU6 should_roll= False days_until_roll= 1
ES 2026-09-11 front= ESU6 should_roll= True  days_until_roll= 0
ES 2026-09-17 front= ESU6 should_roll= True  days_until_roll= -6
ES 2026-09-18 front= ESZ6 should_roll= False days_until_roll= 84
(NQ identical; GC front= GCZ6 throughout, days_until_roll 44 -> 35)
```

Run 2026-09-18. `EquityIndexContractCalendar` (`src/booksmart/core/contract_calendar.py:620-689`)
computes Last Trade Date as the third Friday holiday-adjusted, and defines First Notice as the
expiry itself because both products are cash-settled. The roll window opened **2026-09-11**, seven
calendar days before the cliff, and the calendar was right the whole time. Nothing consulted it:
tier 1b (`confirmed`, seeded from the persisted row in W2) outranks tier 5.

### W4. The "84 days" field is anchored on the wrong contract, and one small method fixes it (measured)

`ContractCalendar.days_until_roll` / `should_roll` (`contract_calendar.py:413-437`) both begin
`front = self.get_front_month(as_of)`, so they answer about the CALENDAR's front month and never
about the contract being served. `_build_info` (`active_instrument.py:672`) passes that straight
into the boot line.

Measured on 2026-09-18, re-anchoring on the served contract with the existing
`_subtract_business_days`:

| served | expiry | first notice | roll_start | days_until_roll SERVED | days_to_expiry | shipped field says |
|---|---|---|---|---|---|---|
| ESU6 | 2026-09-18 | 2026-09-18 | 2026-09-11 | **-7** | **0** | 84 |
| NQU6 | 2026-09-18 | 2026-09-18 | 2026-09-11 | **-7** | **0** | 84 |
| ESZ6 | 2026-12-18 | 2026-12-18 | 2026-12-11 | 84 | 91 | 84 |
| GCZ6 | 2026-11-25 | 2026-10-30 | **2026-10-23** | 35 | 68 | 35 |

Two things fall out. The fix is a **no-op for a healthy product**: GC reads 35 either way, because
GC is on the calendar's own front month. And the primitive needed is one method,
`roll_start(contract)`, which both the DF2 metric and the DF3 calendar arm consume.

### W5. GC's pin is on a fuse, and the repo calendar is a month ahead of the exchange (measured)

Same command as W4. DF1 sets the new ES and NQ pins' removal trigger at 2026-12-11, which is
exactly `ESZ6`/`NQZ6`'s roll-window open and is correct for them, because on a cash-settled index
the repo calendar's expiry IS the exchange's last trading day.

Gold is not that. **The repo's gold calendar is roll-style**: it is built to say "get out", not to
say "the contract dies today". For `GCZ6` the repo calendar's roll window opens **2026-10-23** and
its front month flips to `GCG7` on **2026-10-30**, while exchange first notice is **2026-11-30**
and exchange last trade is **2026-12-29**. So the repo is about five weeks early by construction,
and that is the intent, not a bug: a long gold future must be out before first notice or it is
deliverable.

Two consequences the plan is built on. The `days_to_expiry` alert in B6 is anchored on the repo
`expiry_date`, which for `GCZ6` is **2026-11-25**, exactly **five days** before exchange first
notice. So B6's `< 5` rule pages from about **2026-11-20**, which is the last sane week to be out
of a December gold contract, and the page is the alert working rather than crying wolf. And the
repo calendar's *next* contract is not always a liquid one - after `GCQ6` it names `GCV6`, an
October gold month that barely trades - which is why phase C excludes GC and why no test in this
plan asserts a roll onto `GCV6`.

### W6. DF3's deadlock premise is REFUTED: the roll gate never reads the live tape (mechanism)

Leg F1's fix 2 says `recorded_max_volume_contract` (`core/contract_state.py:130-177`) resolves the
front month from live bars only, so the gate can never observe a crossover. **That function is the
boot seed's tier 3 and the gate never calls it.** `RollGate._daily_volume`
(`core/roll_gate.py:212-219`) calls `self._fetcher.fetch_minute_bars(symbol=..., bar_kind="daily")`,
and `main.py:4805` constructs that fetcher as `HistoricalBarFetcher(nats_client)`, which is an
on-demand history-plant replay through the bridge for whatever symbol it is handed. A live
subscription is not a precondition. `roll_gate.py:78-81` states the intent in its own words: a
missing bar reads as zero volume, and "that is what lets an expired confirmed contract be rolled
off at all".

### W7. But there is a DIFFERENT gate deadlock, and it is the real one (mechanism + record)

`_daily_volume` fetches the **confirmed** contract first and returns None on any status outside
`{"complete", "empty"}` (`roll_gate.py:224-229`), and `run` bails on that None before it ever asks
about the candidate (`:161-163`). `DeriveReplayStatus`
(`services/rithmic-bridge/src/Rithmic/HistoryPlantClient.cs:282-289`) returns `"error"` whenever an
error message is set, and an `rp_code` other than 0 sets one (`:446-448`, `:461-462`).

Rithmic deletes expired contracts from HISTORY_PLANT: memory
`expired-contracts-deleted-from-plant.md` measured `ESM6`, `NQM6`, `GCJ6` and `GCG6` all returning
`rp_code=['7', 'reference data not available']` on 2026-08-05, with live `ESU6` returning 9,850
bars through the identical path as the control. So once the exchange drops the expired month, the
gate asks about a contract that no longer exists, gets `error`, and stands down **forever**. That
is a real deadlock; it is just not the one leg F1 named.

**RESOLVED by the calendar deadline, and this is why the plan needs no tolerance for it (DF6).**
The deadline arm C2 adds is evaluated *before* any fetch, and it fires from the served contract's
own roll window, which opens a week before the contract stops trading: `ESU6`'s window opened
2026-09-11 against a 2026-09-18 last trade. A gate that is running rolls at the window and never
asks HISTORY_PLANT about a contract the exchange has dropped, so the deadlock is unreachable on a
product whose gate is armed.

It is reachable exactly once, on the contract that is *already* stranded when the gate is first
armed, which is today's `ESU6`/`NQU6`. Phase A settles that case by pinning past it, and C3 arms
the gate on a live contract. So the plan carries no code for it. The round-1 plan did - a
"tolerate the confirmed leg's unusable replay" branch - and DF6 deleted it, because its degraded
crossover could put a live product on a wrong contract and its branch is unreachable on all three
products anyway. What survives is the opposite guarantee, pinned by a test: an unusable fetch on a
contract that has *not* reached its deadline still stands the gate down.

### W8. Ordering checks for the phase A recreate (measured)

```
docker ps -a --format '{{.Names}}|{{.Image}}|{{.Status}}'
(Get-Item .env.prod).LastWriteTimeUtc.ToString('o')
docker inspect <c> | ConvertFrom-Json  -> .Config.Labels, .Created, .State.StartedAt
```

Run 2026-09-18T21:2xZ.

| fact | value |
|---|---|
| compose project | `booksmart` |
| service names | `booksmart-es`, `booksmart-nq` (containers `booksmart-booksmart-es-1`, `booksmart-booksmart-nq-1`) |
| `com.docker.compose.project.config_files` | `<repo>\docker-compose.yml,<repo>\deploy\docker-compose.caddy.yml` |
| `.env.prod` last write | **2026-09-14T16:30:11.8065146Z** |
| ES / NQ / GC container `Created` | all **2026-09-14T16:34:57Z** |
| ES / NQ `StartedAt` | 2026-09-18T06:37:37Z |
| GC `StartedAt` | 2026-09-18T19:04:14Z (tonight's restart) |
| image `booksmart-booksmart` created | 2026-09-14T16:34:44Z |

`.env.prod` was written **before** every product container was created, so the cheap discriminator
answers: **nothing is staged in `.env.prod`** and a recreate detonates nothing from it. Each
product has its own image (`booksmart-booksmart`, `-es`, `-nq`).

### W9. The compose blocks, and why the obvious anchor is not unique (mechanism)

`docker-compose.yml:97-138` is `booksmart-es`, `:159-239` is `booksmart-nq`. Both end their
`environment:` map with the SAME four comment lines and `ROLL_GATE_ENABLED: "false"`, so that block
matches twice and cannot be a FIND anchor on its own. The unique lines are
`BOOKSMART_PROFILE: config/profiles/es-draft.yaml` and `...nq-draft.yaml`.
`tests/test_compose_rollout_flags.py:39-40` pins only `HEATMAP_STORE_ENABLED`,
`BOOK_RESEED_ENABLED` and `ROLL_GATE_ENABLED` across the three services, so adding a fourth key
does not disturb it.

### W10. GC's pin is the proof the mechanism works, and the compose comment records the inversion

`docker-compose.yml:19-26` is GC's pin with its 2026-08-03 repoint rationale; `:68-72` records that
the gate was armed on GC alone **because GC is the one product where it provably cannot act**, and
that ES and NQ stay false with no override. `:134-138` and `:235-239` repeat it. That staging is
not a latent risk, it is the state that produced the outage.

### W11. `minute_bars` is keyed per instrument, so a contract switch pools nothing (measured)

```
select instrument, source, count(*), min(timestamp), max(timestamp) from public.minute_bars group by 1,2;

ESU6 history 96898 | 2026-02-12 19:58 -> 2026-09-18 06:38
ESU6 live    21051 | 2026-07-19 22:00 -> 2026-09-18 13:28
NQU6 history 97733 | 2026-02-13 13:32 -> 2026-09-18 06:38
NQU6 live    18221 | 2026-07-19 22:00 -> 2026-09-18 13:28
GCZ6 history 36697 | 2026-08-02 22:00 -> 2026-09-18 19:03
GCZ6 live    10335 | 2026-08-03 05:22 -> 2026-09-18 20:58
(plus GCM6/GCQ6 history and GCQ6 live)
```

Run 2026-09-18. Two readings. The live tape for ES and NQ stops at **13:28Z**, which is F2 and F3
of the diagnosis in a second table. And there is **no ESZ6 or NQZ6 row of any source**, so the
switch does not contaminate a pool: the table is keyed by instrument and the new contract starts
empty and is filled by the boot history replay. What the operator will see is discussed in the
plan body once it is written.

### W12. GCZ6 is the worked precedent for a mid-life repoint (measured)

Same table plus `created_at`: GCZ6's first history row was written `2026-08-03T23:40:14Z` and its
first live row in the same second, which is the recreate that applied the `GCZ6:COMEX` pin.
GCQ6's live tape ends `2026-08-03T20:01Z`. So the last repoint produced a clean handover inside one
process start, with history backfilled immediately, and nothing had to be cleared.

### W13. Every per-instrument table starts EMPTY for the new contract, so the cost is warm-up, not contamination (measured)

```
select 'heatmap_columns' t, instrument, count(*) ... union all liquidity_key_levels
  ... union all volume_profile_snapshots ... union all daily_bars ... group by 1,2;

 heatmap_columns          | ESU6 | 738902     liquidity_key_levels | ESU6 | 182558
 heatmap_columns          | GCZ6 | 738845     liquidity_key_levels | GCQ6 | 202098
 heatmap_columns          | NQU6 | 738940     liquidity_key_levels | GCZ6 | 330473
 volume_profile_snapshots | ESU6 |     43     liquidity_key_levels | NQU6 | 283463
 volume_profile_snapshots | NQU6 |     42     volume_profile_snapshots | GCZ6 | 32
(11 rows; public.daily_bars contributed none, it is empty)
```

Run 2026-09-18. **No `ESZ6` or `NQZ6` row in any of them**, same as `minute_bars` in W11. Every one
of these is keyed by `instrument`, so the switch pools nothing and clears nothing: the new contract
simply has no rows yet.

What refills them is the boot path, and it demonstrably ran this morning:

```
select instrument, source, min(created_at), max(created_at), count(*) from public.minute_bars
  where instrument in ('ESU6','NQU6') and created_at >= '2026-09-18' group by 1,2;

 ESU6 | history | 00:01:00Z -> 06:39:20Z | 241      ESU6 | live | 06:42:00Z -> 13:30:00Z | 224
 NQU6 | history | 00:01:00Z -> 06:39:04Z | 221      NQU6 | live | 06:42:00Z -> 13:30:00Z | 221
```

ES and NQ started at `2026-09-18T06:37:37Z` (W8) and wrote history rows through `06:39Z`, then live
rows from `06:42Z`. So a recreate runs a fresh history replay for whatever instrument is served,
about 90 seconds after start, and live minute bars follow about three minutes in.

The open half is stated as a risk rather than a premise: **whether HISTORY_PLANT serves `ESZ6`/`NQZ6`
back-month bars is not measured here**, and it cannot be measured without a probe against the live
bridge. It is not blocking, because an empty replay degrades the chart's history depth and nothing
else - the live tape is what the detectors consume. W7's `rp_code 7` result is about **expired**
contracts, and ESZ6/NQZ6 are listed and trading, so the expectation is that it works; expectation is
not measurement, so the verification command sits in phase A's checks.

### W14. The monitoring seam for phase B is a pull, not a push (mechanism)

`MonitoringService._collect_cycle` (`src/booksmart/monitoring/service.py:525-572`) calls a handful of
`_collect_*` methods, each of which writes `self._registry.set_gauge("<component>.<name>", value)`;
`_collect_cycle` then flushes to a `{component}.{metric}` snapshot and hands it to
`_evaluate_thresholds`, which walks the module-level `_THRESHOLDS` list (`:90-284`). `db.tape_stalled`
(`:875` sets the gauge, `:108-117` the rule) is the worked example of the whole pattern.

Two properties decide the design:

- **There is no global monitoring accessor.** `get_monitoring_service` does not exist anywhere in
  `src/`, so `core/active_instrument.py` cannot push an alert. But
  `core.active_instrument.get_active_instrument_provider` **does** exist and is already imported
  across module boundaries (`monitoring/specialist_findings_digest.py:18`). So the monitoring service
  **pulls** the contract facts; the provider pushes nothing and gains no dependency.
- **The market-closed filter strips `feed.`, `bridge.` and `options.` prefixes only** (`:555-560`).
  A `contract.` gauge therefore keeps evaluating over the weekend, which is what this alert is for:
  the ES/NQ cliff was a Friday-morning event and the roll window had been open since the previous
  Friday.

One thing the existing rule dict cannot express: `_evaluate_thresholds` reads
`rule.get("sustain", _SUSTAINED_SECONDS)` at `:1150` but hardcodes `_COOLDOWN_SECONDS` at `:1155`,
and those are 120 s and 600 s (`:285-286`). An expiry rule on that cooldown pages every 10 minutes
for the five days before every expiry, which is 144 pages a day and gets the rule deleted. A
per-rule `cooldown` key is one `rule.get` and is in scope for phase B.

CRITICAL routing is already correct: `telegram/bot.py:679-686` sends CRITICAL to
`monitoring_critical_thread_id` and falls back to the monitoring topic when unset.

### W15. One field, one call site, and GC proves the fix is a no-op when healthy (mechanism)

`ActiveInstrumentProvider._build_info` (`core/active_instrument.py:646-674`) already builds the
**served** contract: for any non-calendar source it calls `_contract_from_symbol(symbol, as_of)`, so
`info.contract` is `ESU6`'s `FuturesContract` with its real `expiry_date` and `first_notice_date`
(`core/contract_calendar.py:41-51`). The only line that ignores it is `:672`,
`days_until_roll=self._calendar.days_until_roll(as_of)`, which re-asks the calendar about the
calendar's own front month.

`days_until_roll` has exactly **one** production consumer, the boot line at `main.py:2480-2487`.
`ActiveInstrumentProvider.days_until_roll` (`:514-516`) is a second, thinner wrapper with no
production caller (`tests/test_active_instrument_routing.py:105` only). So re-anchoring the field is
a two-line change with a one-line blast radius, and W4 already measured that GC reads 35 either way.

### W16. 96 of 97 disconnects leave NO server log line, by construction (mechanism + measured)

`WebSocketServer._handler`'s message loop is `async for message in websocket` inside
`try/except websockets.exceptions.ConnectionClosed` (`websocket/server.py:642-656`). Measured on the
installed library:

```
python -c "import websockets, inspect; from websockets.legacy.protocol import WebSocketCommonProtocol as P; print(websockets.version.version); print(inspect.getsource(P.__aiter__))"

14.2
    async def __aiter__(self) -> AsyncIterator[Data]:
        """... The iterator exits normally when the connection is closed with the close
        code 1000 (OK) or 1001 (going away) or without a close code.
        It raises a ConnectionClosedError ... with any other code."""
        try:
            while True:
                yield await self.recv()
        except ConnectionClosedOK:
            return
```

So a clean close falls out of the `for` silently, the `except` never runs, and the only line the
`finally` writes is `logger.debug` (`:656`), which is below the shipped level. The archive agrees:

| log (09-14T16:35Z to 09-18T21:02Z) | `client connected` | `client disconnected` logged |
|---|---|---|
| `booksmart-booksmart-1` (GC) | **97** | **1**, `code=1006` |
| `booksmart-booksmart-es-1` | 96 | 1 |
| `booksmart-booksmart-nq-1` | 96 | 1 |

Three readings, and the third is the one that shapes phase D.

1. The instrument DF4 asks for does not exist for 99% of disconnects. It is not that the reason is
   missing from a line; there is no line.
2. **The churn is identical on all three products**, 97/96/96 over the same window, so it is a
   property of the browser or the edge and not of GC. A GC-specific cause is ruled out.
3. **A clean close means the client closed deliberately** - 1000, 1001 "going away", or no code.
   1001 is what a tab reload, a navigation or a backgrounded tab sends. If the 96 turn out to be
   1001, the "churn" is the operator's own tab and there is no server defect to fix. Nothing on disk
   can currently tell 1000 from 1001 from none, and that single fact is worth more than any other
   instrument in phase D.

Hourly grouping of the GC connects (PowerShell `Select-String` + `Group-Object` over the archive)
puts the two peaks at `2026-09-16T13` with **14** and `2026-09-18T13` with **16**, both the hour
before the 13:30Z cash open. Everything else is 1 to 5 an hour.

### W17. The replay burst is ~1,400 frames per reconnect, measured (measured)

`_replay_buffer` (`websocket/server.py:1017-1057`) already logs its own size. Over the same archive
window:

```
Select-String 'Queued (\d+) replay events' -> 97 lines
min=1  median=1386  max=1437  sum=112486
```

The ceiling is structural: `_HISTORY_TYPES` (`:274-288`+) sums to roughly 1.5k frames across the
rings, and `:383` says so in its own comment ("an RPC REPLY can overtake ~1.5k buffered frames").

So the burst is real and it is large: the 16-reconnect hour on 09-18 pushed about **22,000 replay
frames** at one browser on top of the live stream. **That is not yet evidence that replay causes the
lag**, and DF4 is explicit that a bound ships only if replay is measured as an amplifier. What is
measured is the magnitude and the rate; what is not measured is whether the main thread stalls on
it, which is exactly what the Monday `longtask` recording answers. The bound is therefore planned
as a deferred step with a numeric trigger, not shipped.

### W18. The client discards the close event entirely (mechanism)

`frontend/src/services/ws/worker.ts:153` is `sock.onclose = () => {`, with no parameter, so
`CloseEvent.code`, `.reason` and `.wasClean` are dropped before anything can read them.
`classifyClose` (`services/ws/reconnectPolicy.ts:22-26`) decides on `intentionalClose` and
`sessionEverOpened` alone and never sees a code, which is correct for the state machine and is why
nobody noticed. The worker's status message type is one line,
`frontend/src/services/ws/protocol.ts:198`, and `ConnectionManager.ts:121-127` is where a
`disconnected` status is handled. That is a four-line instrument end to end.

## Premises

One claim per row, one label per row. Where a row's evidence is a working note, that note holds the
command and its output; the note is a transcript of a command run in this session, not a citation to
somebody's conclusion. Every command was run from PowerShell on 2026-09-18.

### The outage and phase A

| claim | label | evidence | when |
|---|---|---|---|
| ES and NQ have written no live minute bar since `2026-09-18T13:28Z` | measured | W11 query over `public.minute_bars` | 2026-09-18 |
| `ESU6` and `NQU6` both expire `2026-09-18`, and their roll window opened `2026-09-11` | measured | W3 | 2026-09-18 |
| Tier 1 (override) outranks tier 1b (confirmed), so a pin needs nothing cleared to take effect | mechanism | `src/booksmart/core/active_instrument.py:526-550` | 2026-09-18 |
| `seed_active_contract` short-circuits on the override and neither reads nor writes `public.active_contract` | mechanism | `src/booksmart/core/contract_state.py:196-203` | 2026-09-18 |
| `public.active_contract` holds `ES -> ESU6:CME` and `NQ -> NQU6:CME`; GC has no row | measured | W2 | 2026-09-18 |
| No `ESZ6` or `NQZ6` row exists in `minute_bars`, `heatmap_columns`, `liquidity_key_levels` or `volume_profile_snapshots` | measured | W11, W13 | 2026-09-18 |
| A product container start writes history rows about 90 s in and its first live minute bar about 5 min in | measured | W13, ES/NQ started `06:37:37Z`, history to `06:39:20Z`, live from `06:42:00Z` | 2026-09-18 |
| `.env.prod` was last written before every product container was created, so nothing in it is staged for a recreate | measured | W8: file `2026-09-14T16:30:11Z`, containers `Created 2026-09-14T16:34:57Z` | 2026-09-18 |
| The running `booksmart-booksmart` image is at HEAD for every path the Dockerfile copies | measured | derived-path `git log --oneline --since=<image created>` returns `commits_since_image_on_image_paths=0` | 2026-09-18 |
| `tests/test_compose_rollout_flags.py` names only `HEATMAP_STORE_ENABLED`, `BOOK_RESEED_ENABLED` and `ROLL_GATE_ENABLED`, so a fourth key disturbs nothing | measured | W9, `tests/test_compose_rollout_flags.py:39-40` | 2026-09-18 |
| The ES/NQ CBOE analytics arm is keyed on the index, not the futures contract, and its basis window is per-process | mechanism | `src/booksmart/options/feeds/cboe_feed.py:117`, `:424-454` | 2026-09-18 |
| The ES/NQ Rithmic UOA tap IS keyed on the active instrument, so it follows the pin with no extra step | mechanism | `src/booksmart/main.py:3064`, `src/booksmart/options/feeds/nats_options_feed.py:319` | 2026-09-18 |
| GC has run on the identical mechanism since 2026-08-03 and its handover was clean inside one process start | measured | W12 | 2026-09-18 |

### Phase B

| claim | label | evidence | when |
|---|---|---|---|
| `days_until_roll` is computed about the calendar's front month and never about the served contract | mechanism | `contract_calendar.py:413-424` (`front = self.get_front_month(as_of)`), consumed at `active_instrument.py:672` | 2026-09-18 |
| Serving `ESU6` on 2026-09-18 the shipped field reads **84** while the served-contract answer is **-7** and days-to-expiry is **0** | measured | W4 | 2026-09-18 |
| Re-anchoring is a no-op for a healthy product: GC reads **35** under both anchors | measured | W4 | 2026-09-18 |
| `days_until_roll` has exactly one production consumer, the boot line | measured | W15, `grep days_until_roll **/*.py`; `main.py:2480-2487` is the only non-test caller | 2026-09-18 |
| `_build_info` already holds the SERVED contract object, so no new lookup is needed | mechanism | `active_instrument.py:646-674`, `_contract_from_symbol` at `:664` | 2026-09-18 |
| `FuturesContract` carries `expiry_date` and `first_notice_date` | mechanism | `contract_calendar.py:41-51` | 2026-09-18 |
| The repo's `GCContractCalendar` is ROLL-STYLE: for `GCZ6` it reports `first_notice_date` 2026-10-30, opens the roll window 2026-10-23, and flips its front month to `GCG7` on 2026-10-30 | measured | `$env:PYTHONPATH="src"; python -c "...GCContractCalendar(roll_days=5)..."` -> `GCZ6 2026-11-25 2026-10-30 2026-10-23 GCG7`, and `get_front_month(2026-10-23)`->`GCZ6`, `get_front_month(2026-10-30)`->`GCG7` | 2026-09-19 |
| COMEX's own `GCZ6` dates are first notice **2026-11-30** and last trade **2026-12-29**, roughly five weeks later than the repo calendar's | mechanism | COMEX 100 oz Gold (GC) contract specification: first notice is the last business day of the month before the delivery month, last trade is the third-last business day OF the delivery month. Not measured from this tree; the repo holds no exchange calendar | 2026-09-19 |
| The repo `GCZ6.expiry_date` is **2026-11-25** | measured | same probe, first column | 2026-09-19 |
| 2026-11-25 is exactly **five days** before COMEX first notice, so B6's `days_to_expiry < 5` rule pages from about **2026-11-20** | measured | same probe: `(date(2026,11,30) - expiry).days` -> `5`; `expiry - 5 days` -> `2026-11-20` | 2026-09-19 |
| On ES and NQ the repo `expiry_date` IS the exchange's last trading day, because both are cash-settled and the calendar sets first notice equal to expiry | mechanism | `contract_calendar.py:620-689`; probe returns `ESU6 2026-09-18 2026-09-18` and `ESZ6 2026-12-18 2026-12-18` | 2026-09-19 |
| There is no global monitoring accessor, so a core module cannot push an alert | measured | W14, `grep get_monitoring_service src/` returns nothing | 2026-09-18 |
| `get_active_instrument_provider` is already imported across module boundaries, so monitoring can PULL | mechanism | `monitoring/specialist_findings_digest.py:18` | 2026-09-18 |
| A `contract.` gauge keeps evaluating when the market is closed; only `feed.`, `bridge.` and `options.` are filtered | mechanism | `monitoring/service.py:555-560` | 2026-09-18 |
| `_evaluate_thresholds` honours a per-rule `sustain` but hardcodes a 600 s cooldown | mechanism | `monitoring/service.py:1150` vs `:1155`, constants at `:285-286` | 2026-09-18 |
| CRITICAL already routes to the `monitoring_critical` topic, falling back rather than suppressing | mechanism | `telegram/bot.py:679-686` | 2026-09-18 |

### Phase C

| claim | label | evidence | when |
|---|---|---|---|
| The roll gate does NOT read the live tape to price the candidate; it fetches daily bars on demand for any symbol | mechanism | `core/roll_gate.py:212-219` and `:78-81`; `main.py:4805` builds `HistoricalBarFetcher(nats_client)` | 2026-09-18 |
| `recorded_max_volume_contract` is the BOOT SEED's tier 3 and the gate never calls it | mechanism | `core/contract_state.py:130-177`; no reference to it in `core/roll_gate.py` | 2026-09-18 |
| `RollGate.run` returns before evaluating the candidate whenever the CONFIRMED contract's replay status is outside `{complete, empty}` | mechanism | `core/roll_gate.py:161-163`, `:224-229`, `_USABLE_STATUSES` at `:57` | 2026-09-18 |
| The bridge derives `"error"` from any non-empty error message, and a non-zero `rp_code` sets one | mechanism | `services/rithmic-bridge/src/Rithmic/HistoryPlantClient.cs:282-289`, `:446-448`, `:461-462` | 2026-09-18 |
| `EQUITY_CONTRACT_MONTHS` is `(3, 6, 9, 12)`, every one a real quarterly roll target | mechanism | `contract_calendar.py:635` | 2026-09-18 |
| `GC_CONTRACT_MONTHS` is `(2, 4, 6, 8, 10, 12)` and INCLUDES October | mechanism | `contract_calendar.py:498` | 2026-09-18 |
| The GC tape has served exactly three contracts, `GCM6`, `GCQ6`, `GCZ6`. October was never served | measured | `select instrument, count(*), sum(volume) from public.minute_bars where instrument like 'GC%' group by 1` returns 3 rows, no `GCV6` | 2026-09-18 |
| The compose file records October as a minor month the platform must not roll into | mechanism | `docker-compose.yml:19-25` | 2026-09-18 |
| The ES and NQ calendars answered `should_roll=True` from 2026-09-11 and flipped the front month to `ESZ6`/`NQZ6` on 2026-09-18 | measured | W3 | 2026-09-18 |
| In the four archived days the bridge logged 990 non-zero `rp_code` lines and every one is `1029, update bit type already exists` on the OPTIONS subscription path, not the history path | measured | `Grep '"rp_code":"[^0]'` -> 990; sample line is `rithmic.options_underlying_subscription_error` | 2026-09-18 |
| A roll onto a contract that does not trade is ALREADY caught, with no new code: `feed.last_tick_age_seconds > 120` is a CRITICAL rule with `sustain: 0`, so it pages within two minutes of an open market going silent | mechanism | `monitoring/service.py:187-196` (`"key": "feed.last_tick_age_seconds"`, `"op": "gt"`, `FEED_STALE_THRESHOLD_SECONDS` = 120 at `:58`, `"severity": "CRITICAL"`, `"sustain": 0`, template `FEED STALE: no market data for {value:.0f}s`) | 2026-09-19 |
| That rule is suppressed while the market is closed, so it cannot fire on a weekend and cannot be read as a silent gate | mechanism | `monitoring/service.py:569` pops `feed.last_tick_age_seconds` from `_alert_state` on the closed branch | 2026-09-19 |

### Phase D

| claim | label | evidence | when |
|---|---|---|---|
| `websockets` 14.2's async iterator exits SILENTLY on close code 1000, 1001 or none and raises only on any other code | mechanism | installed source of `WebSocketCommonProtocol.__aiter__`, printed in W16 | 2026-09-18 |
| The only disconnect line the server can write sits in `except ConnectionClosed`; the `finally` logs at DEBUG | mechanism | `websocket/server.py:642-656` | 2026-09-18 |
| Over four archived days GC logged **97** connects and **1** disconnect; ES 96/1; NQ 96/1 | measured | W16 | 2026-09-18 |
| The churn is the same on all three products, so it is not a GC-specific server behaviour | measured | W16, 97 vs 96 vs 96 over one window | 2026-09-18 |
| Reconnects peak in the hour before the cash open: 14 at `2026-09-16T13` and 16 at `2026-09-18T13`, against 1 to 5 elsewhere | measured | W16 hourly grouping | 2026-09-18 |
| Each reconnect queues a median of **1,386** replay frames, max 1,437, 112,486 in total over 97 reconnects | measured | W17 | 2026-09-18 |
| The browser worker discards `CloseEvent` entirely, so no close code exists client-side either | mechanism | `frontend/src/services/ws/worker.ts:153` | 2026-09-18 |
| `classifyClose` decides on `intentionalClose` and `sessionEverOpened` alone, so adding the code changes no behaviour | mechanism | `frontend/src/services/ws/reconnectPolicy.ts:22-26` | 2026-09-18 |

### Reasons for NOT doing work

Each of these carries a decision as hard as any claim that supports work, so each gets a row.

| claim | label | evidence | when |
|---|---|---|---|
| `deploy.ps1` is the wrong instrument for phase A: it rebuilds the SPA, swaps `frontend/dist`, force-recreates caddy and runs a whole-stack `up -d`, for a change that is two environment keys | mechanism | `scripts/deploy.ps1:24-25`, `:334`, `:354`, `:403`, `:585` | 2026-09-18 |
| A rebuild is not needed for phase A: a compose `environment:` value is not in the image, and the image is already at HEAD for every path it copies | measured | derived-path `git log` returns 0; `environment:` is resolved by compose at container create | 2026-09-18 |
| No state needs clearing before phase A, because the override path never reads the persisted row | mechanism | `contract_state.py:196-203` | 2026-09-18 |
| No basis reset step is needed for ES/NQ options, because the CBOE basis window is a per-process deque that a recreate starts empty | mechanism | `options/feeds/cboe_feed.py:117` (`deque(maxlen=5)`) | 2026-09-18 |
| A date-sensitive expiry test is NOT added: a small test may not read the wall clock, and a suite that goes red on a Friday pages nobody, while deliverable 7 pages the operator | mechanism | `tests/conftest.py` size taxonomy (D497): small is "no wall clock"; `telegram/bot.py:679-686` is the path that reaches a human | 2026-09-18 |
| The calendar deadline is NOT extended to GC in phase C, because the repo GC calendar's next contract after `GCQ6` is `GCV6` and a deadline arm would roll a live product into it | mechanism | `contract_calendar.py:498` (`GC_CONTRACT_MONTHS` includes 10); probe: `GCQ6 ... next GCV6` | 2026-09-19 |
| The tape confirms October gold was never served, so that roll target is not merely thin here, it is unprecedented | measured | `select instrument, count(*), sum(volume) from public.minute_bars where instrument like 'GC%' group by 1` returns 3 rows, no `GCV6` | 2026-09-18 |
| Step C4 of the round-1 plan ("tolerate the confirmed leg's unusable replay") is NOT built: its branch is unreachable on all three products, and its degraded crossover is the one path in the plan that could put a live product on a wrong contract | mechanism | on ES/NQ the C2 deadline arm returns before the fetch (`roll_gate.py:134-171` with the arm inserted ahead of `:160`); on GC `run` returns at `:134-135` on `provider.contract_override`, and GC is pinned in every phase | 2026-09-19 |
| No durable GC roll is built: it needs a liquid-month list and a measured crossover date, neither of which exists here, and GC is pinned and alerted in the meantime | mechanism | the four GC calendar rows in Phase B; `docker-compose.yml:26` pins `GCZ6:COMEX` | 2026-09-19 |
| **Not measured and it matters**: the date gold's volume actually crosses from December to February. Nothing in this plan establishes it, and it is the fact a durable GC roll would need | OPEN | no command run; the tape holds `GCZ6` only, so the crossover has not happened yet | 2026-09-19 |
| No new alert is added for a deadline roll onto a dead contract, because the feed-stale CRITICAL already covers it | mechanism | the two feed-stale rows in the Phase C table | 2026-09-19 |
| The disagreement gauge does NOT move a contract and does NOT write state: it is observability only, so a stale pin raises a WARNING and nothing re-resolves | mechanism | DP13 below; `active_instrument.py:600-618` keeps its two `return`s | 2026-09-19 |
| The replay bound is NOT shipped: DF4 conditions it on replay being measured as an amplifier of the LAG, and what is measured is the burst's size and rate, never a main-thread stall | measured (the burst) + OPEN (the stall) | W17 measures 1,386 frames; nothing measures the browser | 2026-09-18 |
| The reconnect backoff is NOT touched in phase D: 96 of 97 closes were clean, which means the client closed deliberately, and a backoff change would hide the cause before it is known | mechanism | W16, `websockets.__aiter__` only exits silently for 1000/1001/none | 2026-09-18 |
| The bridge's front-month push is NOT re-armed: D9 made it observability-only because the Rithmic flag carries no liquidity gate, and this plan adds an alert on it instead | mechanism | `core/active_instrument.py:580-594` docstring | 2026-09-18 |

### OPEN, as blockers, scoped to the step each one blocks

1. **Whether the browser's main thread actually stalls on the replay burst.** Blocks the replay
   bound, which this plan deliberately does not contain. Deliverable 13 is the measurement.

**A note that is no longer a blocker.** The round-1 plan blocked phase C on *"does HISTORY_PLANT
still serve `ESU6` after expiry, and with what `rp_code`?"*, because deliverable 9 of that plan
depended on the answer. DF6 deleted that deliverable, and the question went with it: C2's deadline
arm is evaluated **before** any fetch and fires a week before the contract stops trading, so an
armed gate never asks HISTORY_PLANT about a month the exchange has dropped. The question is still
interesting and still unanswerable from here - `HISTORY_PLANT` allows one session per login, so a
probe can evict the live one - but nothing in this plan waits on it. W7 carries the reasoning.

## Decisions

Each line is a call taken here, with the reason. A resume does not re-open these.

- **DP1. The pin goes in `docker-compose.yml`, not in `.env.prod`.** Same mechanism GC uses, visible
  in git, reviewable in a diff, and it takes effect on a recreate rather than lying dormant for days
  the way an `.env.prod` edit does. The secrets rule also forbids opening that file at all.
- **DP2. Phase A ships as `finished but unapplied`.** The code change and the test are committed; the
  recreate is an operator action with its own runbook. DF1 says targeted recreate and the anti-goals
  forbid `deploy.ps1`.
- **DP3. The compose test checks SHAPE, not dates.** It refuses a malformed pin and a pin whose
  exchange contradicts the product. It does not assert that the pinned contract is unexpired, because
  that needs the wall clock, and the runtime alert in phase B is the instrument that reaches a human.
- **DP4. The expiry primitive is `roll_start(contract)` on `ContractCalendar`**, with
  `days_until_roll_for(contract, as_of)` on top of it. One method, built on the existing
  `_subtract_business_days`, consumed by both the phase B metric and the phase C deadline. The
  existing `days_until_roll(as_of)` stays, unchanged, so nothing else moves.
- **DP5. `days_until_roll` on `ActiveInstrumentInfo` is re-anchored rather than joined by a second
  field.** A field that reads 84 for a dead contract is not a missing field, it is a wrong one, and
  leaving it beside a correct one guarantees somebody reads the wrong one. `days_to_expiry` is added
  because it is the number a human acts on.
- **DP6. Monitoring PULLS the contract facts.** `MonitoringService` already collects on a cycle and
  `get_active_instrument_provider()` is a proven cross-module accessor, so this needs no wiring in
  `main.py` and gives the provider no dependency on monitoring.
- **DP7. The CRITICAL threshold is `days_to_expiry < 5`, with a 6-hour cooldown.** Five business days
  is the calendar's own `DEFAULT_ROLL_DAYS`, so the alert and the roll agree by construction rather
  than by a second number. Six hours because the default 600 s cooldown would page 144 times a day
  for five days before every expiry, and an alert at that rate gets deleted.
- **DP8. `push_disagrees_with_confirmed` becomes a WARNING, not a CRITICAL.** It fired at
  `10:39:28Z` on the outage day and it is a genuine early signal, but the bridge flag has no
  liquidity gate and flagged `GCV6` 32 days early on 2026-07-23, so a CRITICAL on it would train the
  operator to ignore the topic that deliverable 7 depends on.
- **DP9. The durable roll is "calendar as deadline, volume as optimiser", on ES and NQ only.** The
  gate keeps rolling early when volume crosses; it additionally rolls no later than the served
  contract's own `roll_start`. GC is excluded on measurement, not on caution: the repo's gold
  calendar is roll-style and its month set includes October, so its next contract after `GCQ6` is
  `GCV6`, a month the tape has never served and `docker-compose.yml:19-25` records as the wrong one.
  A deadline arm on GC would roll a live product into it. Gold needs a liquid-month list and a
  measured crossover date before it can have a deadline; both are anti-goals here and both are named
  in Risks and in the work-inventory row due 2026-11-13.
  **One property of the deadline arm an operator would not expect, so it is stated here (H16): it
  advances exactly ONE contract per run.** The candidate is
  `get_next_contract(contract_for_symbol(confirmed))`, which is one step, so a product whose
  confirmed row has been stale across more than one expiry serves a dead contract until it catches
  up, one contract per cron tick. It does not double-roll: after the first roll the new contract's
  own window has not opened, so `_deadline_reached` is False. It is a catch-up rate, not a
  correctness defect, and the phase A pin is what covers the stranded case today.
- **DP10. Phase C removes the ES and NQ pins in the SAME operator window as it arms the gate**, and
  retires the `public.active_contract` rows first. Any other order re-creates the outage (W2).
  **GC's pin is not removed by this plan and no step tells the operator to remove it.** Removing it
  without a replacement lands GC on `GCG7` the moment the repo calendar flips, 2026-10-30, with no
  liquidity check in front of that choice. GC's pin is re-cut by hand to the next liquid month when
  B6 pages, which for `GCZ6` is about 2026-11-20.
- **DP11. Phase D ships instruments only.** Four of them, each answering a different question, and a
  runbook. No fix, no bound, no backoff change. DF4 says instrument first and the churn's cause is
  genuinely unknown: 96 of 97 closes were clean, which is what a tab reload looks like.
- **DP12. The anchor instrument is a sibling script, `tasks/platform-freeze-find-count.py`.** The
  package-A one cannot be reused: its `PATH` regex is
  `(?:src|tests|frontend)/[\w/.-]+\.(?:py|tsx|ts)` and matches neither `docker-compose.yml` nor a
  `.ps1`, so every compose FIND block would resolve to the wrong target or to none.

The four below were taken in review round 1 and supersede nothing above; DF6 to DF10 in
`tasks/platform-freeze-2026-09-18.md` are the rulings they implement.

- **DP13. The disagreement check runs AHEAD of the override return, and is observability only**
  (DF8). `_on_feed_front_month_change` returns at `active_instrument.py:606` whenever an override is
  set, which is every product in phases A and B, so a check placed after it can never fire. The
  recording moves above that return. It moves no contract and writes no state: both `return`s stay
  exactly where they are, and the only new effect is one attribute. **A stale pin is the case the
  alert exists for**, so it must fire while a pin is set, which is the whole reason the order
  matters. The gauge **clears when the bridge and the served contract agree again** - no latch - so
  the operator sees a live disagreement, not a history of one. Severity stays WARNING (DP8): the
  bridge's front-month flag carries no liquidity gate (D9), so it is not allowed to page. The
  CRITICAL on this surface is B6's `days_to_expiry`.
- **DP14. A contract check that throws becomes a SECOND GAUGE, `contract.metric_failed`, not a
  sentinel value on an existing one** (DF10). A sentinel makes one alert mean two things whose
  operator actions differ: `days_to_expiry = -999` would page "re-cut the pin" when what happened is
  "the collector crashed". The second gauge is 1.0 on failure and **0.0 on success**, so it clears
  by itself, and it carries CRITICAL with the same 6-hour cooldown as DP7, because a contract check
  that is silently dead is how this outage stayed invisible for a month. `_collect_contract_metric`
  narrows its `except Exception` to the two failures that are actually possible - the provider
  accessor raising, and the contract lookup raising - and re-raises nothing.
- **DP15. Phase C is three steps, not five** (DF6). The round-1 C4 is deleted with its deliverable.
  Its red test, the round-1 C3, is **rewritten on index symbols and merged into C1**, because both
  of C1's and C3's tests now pin exactly one production change, C2's deadline arm: the stranded-ES
  test is red before C2 and green after, and the stand-down control is the guard that stops C4 from
  being re-introduced. Red-before-green puts both in one red commit. Keeping C3 as its own step
  after C2 would ship a test that is green on arrival, which is the shape red-before-green exists to
  forbid; moving it before C2 would give one green step two red commits for no gain. The round-1 C5
  runbook becomes C3. **There is no step C4 and no step C5 in this plan.**
- **DP16. The implementer's Cline or opencode leg is gated on a CRLF probe before the first real
  edit** (DF9). 16 of the 18 files this plan touches are CRLF on disk and `core.autocrlf` is `true`,
  so an editor that normalises line endings rewrites a whole file for a one-line change and every
  later FIND in that file stops matching. The gate is one throwaway edit on a scratch CRLF file
  outside the tree, with the bytes read back, and it is at the top of the Steps section. The
  instrument prints the per-file answer in its `eol` column so the exposure is visible per FIND.

## Steps

Every step is one commit. A step labelled **red** must be committed on its own and must FAIL for the
stated reason before the next step is written. No command below runs longer than 30 s; anything that
does is named as the dispatching session's job.

### Gate 0. The CRLF probe, before the first implementation leg is dispatched (DF9)

**This is the dispatching session's job, not the implementer's, and no step below may start until
it passes.** `git config core.autocrlf` is `true` on this host, so git stores LF and checks out
CRLF, and **16 of the 18 files this plan touches are CRLF on disk**. The two that are not are
`src/booksmart/core/contract_state.py` and `src/booksmart/core/roll_gate.py`. The instrument's `eol`
column prints the answer for every FIND block, so the exposure is visible per target.

The hazard is not cosmetic. An editor that writes LF into a CRLF file rewrites **every line**, so a
one-line change lands as a whole-file diff, every later FIND block in that file stops matching, and
the reviewer cannot see what actually changed. It is the same failure `sed -i` produces and it is
silent.

Run this, dispatching the implementer at the scratch file with the one-line brief in the comment:

```powershell
$g = Join-Path $env:TEMP "crlf-gate-$(Get-Random).txt"
[IO.File]::WriteAllText($g, "alpha`r`nbeta`r`ngamma`r`n")
# Dispatch ONE throwaway leg at $g with exactly this brief:
#   In <$g>, replace the line "beta" with "BETA". Change nothing else.
([BitConverter]::ToString([IO.File]::ReadAllBytes($g))) -replace '-',' '
Remove-Item $g -Force
```

**PASS** is exactly this, measured 2026-09-19:

```
61 6C 70 68 61 0D 0A 42 45 54 41 0D 0A 67 61 6D 6D 61 0D 0A
```

**FAIL** is any `0A` with no `0D` in front of it. The whole-file-normalising failure looks like
this, also measured:

```
61 6C 70 68 61 0A 42 45 54 41 0A 67 61 6D 6D 61 0A
```

On a FAIL, do not dispatch the leg. Either hand the CRLF files to a session that edits them with
the `Edit` tool, or convert the target file to LF in its own committed prefactor first so the
implementer's diff is readable. The same gate applies to package A; it is recorded here and is not
edited into that plan.

### Phase A - restore ES and NQ

| step | commit | kind |
|---|---|---|
| A1 | `test(compose): pin that every product can move its contract` | red |
| A2 | `fix(compose): pin ES and NQ to the December contracts` | green |
| A3 | operator runbook, no commit | apply |

#### A1 (red). The disjunction nobody was asserting

`tests/test_compose_rollout_flags.py` is the file: it already owns the per-service `environment:`
block and its own docstring explains why an OMISSION is what gets pinned here.

FIND (exactly once at HEAD) in `tests/test_compose_rollout_flags.py`:

```python
from __future__ import annotations

from pathlib import Path

import pytest
import yaml
```

REPLACE with:

```python
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from booksmart.products import get_product
```

FIND (exactly once at HEAD) in the same file:

```python
        assert interval > 0 and 1000 % interval == 0, (
            f"{name} declares {LIVE_INTERVAL}={raw}, which does not divide 1000 "
            f"exactly. ColumnSampler refuses it at construct, so this ships a "
            f"product whose heatmap cannot start."
        )
```

REPLACE with:

```python
        assert interval > 0 and 1000 % interval == 0, (
            f"{name} declares {LIVE_INTERVAL}={raw}, which does not divide 1000 "
            f"exactly. ColumnSampler refuses it at construct, so this ships a "
            f"product whose heatmap cannot start."
        )


# Contract resolution, after the 2026-09-18 ES/NQ freeze.
#
# Both products went dark at the third-Friday open because neither service could
# move its own contract: the gate was disabled and no override was set, so the
# persisted confirmed row kept answering with a contract that had stopped
# trading. The calendar had said "roll" since 09-11 and nothing asked it.
#
# What is pinned is the DISJUNCTION, never either arm. A pin is a stopgap and
# the gate is the durable answer, so which arm a product is on moves; having
# neither is the defect, and it is silent.

PIN = "RITHMIC_CONTRACT_OVERRIDE"
GATE = "ROLL_GATE_ENABLED"
PIN_SHAPE = re.compile(r"^[A-Z]{2,3}[FGHJKMNQUVXZ]\d:[A-Z]+$")


@pytest.mark.parametrize("service", PRODUCT_SERVICES)
def test_every_product_can_move_its_own_contract(service: str) -> None:
    env = _compose()["services"][service].get("environment") or {}
    assert PIN in env or env.get(GATE) == "true", (
        f"{service} declares neither {PIN} nor {GATE}=true, so nothing can move "
        f"its contract: the persisted confirmed row outranks the calendar and "
        f"the bridge push is observability-only (D9). That is the 2026-09-18 "
        f"freeze, and it is silent - the boot line reports a healthy product."
    )


@pytest.mark.parametrize("service", PRODUCT_SERVICES)
def test_a_declared_pin_names_this_products_own_contract(service: str) -> None:
    env = _compose()["services"][service].get("environment") or {}
    if PIN not in env:
        pytest.skip(f"{service} carries no {PIN}")
    raw = env[PIN]
    assert isinstance(raw, str) and PIN_SHAPE.match(raw), (
        f"{service} declares {PIN}={raw!r}, which is not SYMBOL:EXCHANGE with a "
        f"month code and a year digit. The provider hands it to the bridge "
        f"verbatim, so a typo subscribes to nothing and the product is dark."
    )
    symbol, exchange = raw.split(":", 1)
    spec = get_product(Path(env["BOOKSMART_PROFILE"]).stem.split("-")[0].upper())
    assert symbol[:-2] == spec.root_symbol and exchange == spec.exchange, (
        f"{service} pins {raw} while running {spec.product_id} "
        f"({spec.root_symbol}/{spec.exchange}). A pin naming another product's "
        f"root or exchange is a subscription nobody receives."
    )
```

Verify, and this is the RED state that must be committed:

```
PYTHONPATH=src python -m pytest tests/test_compose_rollout_flags.py -q
```

Expected: **2 failed, 1 skipped, 8 passed** (exact pass count may differ; the two failures are what
matters). The two failures are `test_every_product_can_move_its_own_contract[booksmart-es]` and
`[booksmart-nq]`, each on the message above. `[booksmart]` PASSES - that is the positive control,
and a run where all three fail means `_compose()` broke rather than the premise holding. The one
skip is `test_a_declared_pin_names_this_products_own_contract` for a service with no pin; GC's case
passes and proves the shape assertions are not vacuous.

#### A2 (green). The two pins

FIND (exactly once at HEAD) in `docker-compose.yml`:

```yaml
      BOOKSMART_PROFILE: config/profiles/es-draft.yaml
      # Mech sprint D21: specialists retired. See the GC service above for the
      # full rationale and the rebuild + migration 0028 precondition.
      AI_SPECIALIST_ENABLED: "false"
```

REPLACE with:

```yaml
      BOOKSMART_PROFILE: config/profiles/es-draft.yaml
      # Mech sprint D21: specialists retired. See the GC service above for the
      # full rationale and the rebuild + migration 0028 precondition.
      AI_SPECIALIST_ENABLED: "false"
      # Contract pin (added 2026-09-18): ESU6 stopped trading at the third-Friday
      # open and this product went dark for the rest of the session. Nothing here
      # could move it: the gate below is false, the bridge push is
      # observability-only (D9), and the persisted confirmed row outranks the
      # calendar, which had said "roll" since 09-11. STOPGAP. Removal trigger:
      # when the durable roll ships (phase C of
      # tasks/platform-freeze-fix-plan-2026-09-18.md), or 2026-12-11, ESZ6's own
      # roll window, whichever comes first. Removing it WITHOUT first retiring
      # the public.active_contract row re-creates the outage.
      RITHMIC_CONTRACT_OVERRIDE: "ESZ6:CME"
```

FIND (exactly once at HEAD) in `docker-compose.yml`:

```yaml
      BOOKSMART_PROFILE: config/profiles/nq-draft.yaml
      # Mech sprint D21: specialists retired. See the GC service above for the
      # full rationale and the rebuild + migration 0028 precondition.
      AI_SPECIALIST_ENABLED: "false"
```

REPLACE with:

```yaml
      BOOKSMART_PROFILE: config/profiles/nq-draft.yaml
      # Mech sprint D21: specialists retired. See the GC service above for the
      # full rationale and the rebuild + migration 0028 precondition.
      AI_SPECIALIST_ENABLED: "false"
      # Contract pin (added 2026-09-18): see the ES service above for the full
      # rationale. NQU6 died on the same third-Friday open, from the same three
      # causes, at the same minute. STOPGAP. Removal trigger: when the durable
      # roll ships (phase C of tasks/platform-freeze-fix-plan-2026-09-18.md), or
      # 2026-12-11, NQZ6's own roll window, whichever comes first. Removing it
      # WITHOUT first retiring the public.active_contract row re-creates the
      # outage.
      RITHMIC_CONTRACT_OVERRIDE: "NQZ6:CME"
```

Verify:

```
PYTHONPATH=src python -m pytest tests/test_compose_rollout_flags.py -q
python -m ruff check --no-cache tests/test_compose_rollout_flags.py
```

Expected: `11 passed` and `All checks passed!`. No skip remains - all three services now carry a pin,
so the shape test runs on all three.

Mutations for A2, each applied, confirmed to kill the named test, then reverted:

| mutant | applied to | must fail |
|---|---|---|
| `"ESZ6:CME"` -> `"ESZ6:COMEX"` | `docker-compose.yml` | `test_a_declared_pin_names_this_products_own_contract[booksmart-es]` |
| `"NQZ6:CME"` -> `"NQU6:CME"` | `docker-compose.yml` | nothing, and that is CORRECT and must be reported as a survivor: the test pins shape and product agreement, never the month, per DP3. The month is deliverable 7's job. |
| delete the `RITHMIC_CONTRACT_OVERRIDE` line from `booksmart-es` | `docker-compose.yml` | `test_every_product_can_move_its_own_contract[booksmart-es]` |
| `assert PIN in env or env.get(GATE) == "true"` -> `assert PIN in env or GATE in env` | the test | `[booksmart-es]` must still fail after A2 is reverted; if it passes, the `== "true"` half is unpinned and the test would accept `ROLL_GATE_ENABLED: "false"` as a mover |

The second row is a deliberate declared survivor. Report it; do not "fix" it by asserting the month,
which is the date-sensitive test DP3 rejects.

#### A3 (apply). The operator runbook - nothing below is run by the implementer

This is the whole of what makes ES and NQ live again. It is a **targeted recreate of two services**.
It is not a deploy, and `scripts/deploy.ps1` must not be used: it rebuilds the SPA, swaps
`frontend/dist`, force-recreates caddy, and brings the whole stack up.

**Before.** Run from PowerShell, in the repo root. All four are read-only.

```powershell
# 1. Nothing staged in .env.prod: every product container must be NEWER than the file.
(Get-Item .env.prod).LastWriteTimeUtc.ToString('o')
docker inspect booksmart-booksmart-es-1 booksmart-booksmart-nq-1 --format '{{.Name}} {{.Created}}'

# 2. The pin is what you think it is.
Select-String -Path docker-compose.yml -Pattern 'RITHMIC_CONTRACT_OVERRIDE'

# 3. The tree is clean apart from this change.
git status --porcelain docker-compose.yml tests/test_compose_rollout_flags.py

# 4. Nothing staged on the two live bind mounts (H6). Both are read once and CACHED, so a
#    recreate is the moment any edit since the last process start takes effect.
(Get-ChildItem -Recurse -File config, skills | Sort-Object LastWriteTimeUtc -Descending |
  Select-Object -First 1).LastWriteTimeUtc.ToString('o')
docker inspect booksmart-booksmart-es-1 booksmart-booksmart-nq-1 --format '{{.Name}} {{.State.StartedAt}}'
git status --porcelain -- config skills
```

Check 1 is the D340 discriminator: if the file's timestamp is EARLIER than both `Created` stamps,
nothing in `.env.prod` is staged and the recreate detonates nothing from it. Measured on
2026-09-18 the file reads `2026-09-14T16:30:11Z` against containers created `2026-09-14T16:34:57Z`,
so it passes; re-run it, because both sides move.

Check 4 reads the other way round and is the one this repo has already been burned by. `./config`
and `./skills` are bind-mounted into both services (`docker-compose.yml:146-149`; measured
2026-09-19, `docker inspect` shows `...\skills -> /app/skills` and `...\config -> /app/config` on
`booksmart-booksmart-es-1`). **If the newest payload under either directory is NEWER than
`StartedAt`, or the porcelain is non-empty, stop.** An edit made since the last process start is
inert in the running process and lands in full on the recreate, which is exactly the 2026-08-14
incident: a `{{svi_gate}}` token the deployed image could not fill, and a deleted
`config/templates/es-default.yaml`. A watchdog runs here, so the failure mode is a crash loop, and
on the two services this runbook exists to restore that turns a restore into a longer outage.
Measured 2026-09-19 it passes: newest payload `2026-09-05T23:37:23Z`
(`config\profiles\es-draft.yaml`), `StartedAt` `2026-09-18T06:37:37Z` on both, porcelain empty.

**Apply.**

```powershell
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml --env-file .env.prod -p booksmart up -d --force-recreate --no-deps booksmart-es booksmart-nq
```

**Both `-f` files are load-bearing and dropping either is a config change, not a shorthand.** The
running project was created from both: measured 2026-09-19,
`docker inspect booksmart-booksmart-es-1 | ConvertFrom-Json` gives
`.Config.Labels.'com.docker.compose.project.config_files'` =
`...\docker-compose.yml,...\deploy\docker-compose.caddy.yml`. A bare `docker compose up -d` renders
the project from `docker-compose.yml` alone, which is a different composition of the same project
name, and `deploy/docker-compose.caddy.yml:29-33` is where `ports: !reset []` closes the nats and
timescaledb host ports as a deliberate production security boundary (D323). Name both files on
every compose command in this runbook.

`--no-deps` is load-bearing: without it compose may touch `timescaledb`, `nats` and
`rithmic-bridge`, which every other product is using. `--force-recreate` is what makes compose read
the new `environment:` value; a `restart` does not, because the environment is fixed at container
create.

**After.** The first is the one that decides it.

```powershell
docker compose -p booksmart logs --tail 200 booksmart-es | Select-String 'Active instrument'
docker compose -p booksmart logs --tail 200 booksmart-nq | Select-String 'Active instrument'
```

Expected within about 30 seconds of the start:
`Active instrument: ESZ6:CME seed=... resolved=override override=True days_until_roll=84`.
The `days_until_roll=84` is correct here and is also the defect deliverable 5 fixes: it is the
CALENDAR's number, and for ESZ6 the calendar's front month IS ESZ6, so the two agree by accident.

Then, at the timings measured in W13:

```powershell
# ~90 s in: the history replay for the new contract.
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, source, count(*), max(timestamp) from public.minute_bars where instrument in ('ESZ6','NQZ6') group by 1,2;"
```

Expected: `history` rows for both within two minutes. **If the history rows never appear it is not a
failed recreate** - it means HISTORY_PLANT does not serve the back month and the chart starts with
no depth. The live tape is unaffected and the detectors run off it, so it is not a rollback trigger.

Live bars cannot appear before the market opens. The market is closed until **2026-09-20 22:00Z**,
so a recreate run over the weekend is verified on the boot line and the history rows alone, and the
live row check is deferred to Sunday evening:

```powershell
# Sunday after 22:00Z, or Monday.
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, source, count(*), max(timestamp) from public.minute_bars where instrument in ('ESZ6','NQZ6') and source = 'live' group by 1,2;"
```

**Record.** Allocate TWO `Dnnn` rows in `docs/work-inventory.md` at the moment of applying, per
D241: grep that file for the highest `**Dnnn**`, take the next two, and commit the append
path-scoped immediately.

The first row records the ES and NQ stopgap and needs all three of: the owner, the removal trigger
(**phase C, or 2026-12-11, whichever is first**), and the removal hazard (retire the
`public.active_contract` row first).

The second row is the one DF7 requires, and it is about **gold, which this plan does not fix**. It
records that a durable GC roll is an anti-goal here and names what it would need: a liquid-month
list for gold, and the measured date gold's volume crosses from December to February, neither of
which exists today. Its trigger date is **2026-11-13**. The reason for that date: the repo
calendar's roll window for `GCZ6` opens 2026-10-23 and its front month flips to `GCG7` on
2026-10-30, while exchange first notice is 2026-11-30; B6's CRITICAL pages from about 2026-11-20,
and 2026-11-13 leaves a week to act before it does. **Nothing in this runbook removes GC's pin.**

**Rollback.** Revert the two compose keys and re-run the same `up -d --force-recreate --no-deps`
with both `-f` files.
Nothing persisted changes, because the override path never writes `public.active_contract`, so a
rollback returns the products to exactly the dark state they are in now and loses nothing.

### Phase B - make expiry loud (DF2)

| step | commit | kind |
|---|---|---|
| B1 | `test(calendar): pin the roll window of a named contract` | red |
| B2 | `feat(calendar): add roll_start for a named contract` | green |
| B3 | `test(instrument): pin expiry against the served contract` | red |
| B4 | `fix(instrument): anchor the roll window on what is served` | green |
| B5 | `test(monitoring): pin the contract expiry alert` | red |
| B6 | `feat(monitoring): page on a contract about to expire` | green |

#### B1 (red). The calendar can only be asked about its own front month

FIND (exactly once at HEAD) in `tests/test_contract_calendar.py`:

```python
from booksmart.core.contract_calendar import GCContractCalendar
```

REPLACE with:

```python
from booksmart.core.contract_calendar import (
    EquityIndexContractCalendar,
    GCContractCalendar,
)
```

FIND (exactly once at HEAD) in `tests/test_contract_calendar.py`:

```python
        assert days <= 0


class TestContractChain:
```

REPLACE with:

```python
        assert days <= 0


class TestNamedContractRollWindow:
    """The question the 2026-09-18 freeze needed and nothing could ask.

    ``days_until_roll(as_of)`` resolves the calendar's OWN front month first, so
    a product serving a contract that has already expired gets the successor's
    comfortable number. ES read 84 on the morning ESU6 stopped trading. These
    cases ask about a NAMED contract instead.
    """

    def test_an_expired_index_contract_is_deep_inside_its_own_roll_window(self) -> None:
        calendar = EquityIndexContractCalendar(root="ES", exchange="CME")
        esu6 = calendar.get_contract("U", 2026)

        assert calendar.roll_start(esu6) == date(2026, 9, 11)
        assert calendar.days_until_roll_for(esu6, date(2026, 9, 18)) == -7

    def test_the_calendars_own_front_month_disagrees_on_the_same_day(self) -> None:
        """The control, and it is the whole defect in two lines."""
        calendar = EquityIndexContractCalendar(root="ES", exchange="CME")

        assert calendar.days_until_roll(date(2026, 9, 18)) == 84
        esu6 = calendar.get_contract("U", 2026)
        assert calendar.days_until_roll_for(esu6, date(2026, 9, 18)) == -7

    def test_a_healthy_product_reads_the_same_under_both(self) -> None:
        """GC on 2026-09-18 is serving the calendar's front month, so the two
        must agree. A change that moved this number moved a healthy product."""
        calendar = GCContractCalendar(roll_days=5)
        gcz6 = calendar.get_contract("Z", 2026)

        assert calendar.days_until_roll_for(gcz6, date(2026, 9, 18)) == 35
        assert calendar.days_until_roll(date(2026, 9, 18)) == 35


class TestContractChain:
```

Verify, and this is the RED state:

```
PYTHONPATH=src python -m pytest tests/test_contract_calendar.py -q
```

Expected: **3 failed**, all three with
`AttributeError: 'EquityIndexContractCalendar' object has no attribute 'roll_start'` or
`... 'days_until_roll_for'`. Everything else in the file passes. If
`test_a_healthy_product_reads_the_same_under_both` fails on the `days_until_roll(...) == 35` half
after B2, the change was not behaviour-preserving and B2 is wrong.

#### B2 (green). One primitive, and the old method reduced to it

FIND (exactly once at HEAD) in `src/booksmart/core/contract_calendar.py`:

```python
    def days_until_roll(self, as_of: date) -> int:
        """Calculate days remaining before roll window begins.

        Args:
            as_of: Reference date

        Returns:
            Days until roll window starts. Negative if already in roll window.
        """
        front = self.get_front_month(as_of)
        roll_start = self._subtract_business_days(front.first_notice_date, self.roll_days)
        return (roll_start - as_of).days
```

REPLACE with:

```python
    def roll_start(self, contract: FuturesContract) -> date:
        """The date the roll window opens for a NAMED contract.

        Not the same question as :meth:`days_until_roll`, which resolves the
        calendar's own front month first and so reports a healthy number for a
        product serving a contract that has already expired (2026-09-18).
        """
        return self._subtract_business_days(contract.first_notice_date, self.roll_days)

    def days_until_roll_for(self, contract: FuturesContract, as_of: date) -> int:
        """Days until ``contract``'s roll window opens. Negative once inside it."""
        return (self.roll_start(contract) - as_of).days

    def days_until_roll(self, as_of: date) -> int:
        """Calculate days remaining before roll window begins.

        Args:
            as_of: Reference date

        Returns:
            Days until roll window starts. Negative if already in roll window.
        """
        return self.days_until_roll_for(self.get_front_month(as_of), as_of)
```

Verify:

```
PYTHONPATH=src python -m pytest tests/test_contract_calendar.py -q
python -m ruff check --no-cache src/booksmart/core/contract_calendar.py
```

Expected: all pass, `All checks passed!`. `should_roll` is unchanged and still routes through
`days_until_roll`, so `TestRollWindow` passing is the behaviour-preservation proof.

Mutations for B2:

| mutant | must fail |
|---|---|
| `roll_start` returns `contract.expiry_date` instead of the subtraction | `test_an_expired_index_contract_is_deep_inside_its_own_roll_window` (`roll_start` would be 09-18, not 09-11) |
| `days_until_roll_for` returns `(as_of - self.roll_start(contract)).days` (sign flip) | the same test, on `-7` vs `7` |
| `days_until_roll` keeps `self.get_front_month(as_of)` but passes `as_of=date.today()` | `test_the_calendars_own_front_month_disagrees_on_the_same_day` |
| `self.roll_days` -> `5` hardcoded in `roll_start` | nothing, because both calendars default to 5. **Declared survivor**: report it. Killing it would need a third calendar with a different roll window, which does not exist. |

#### B3 (red). The served contract, in the info object the boot line prints

FIND (exactly once at HEAD) in `tests/test_active_instrument_routing.py`:

```python
    def test_days_until_roll(self):
        """days_until_roll returns correct count."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # Check that days_until_roll returns an integer
        days = provider.days_until_roll(as_of=date(2026, 2, 1))
        assert isinstance(days, int)
        # Should be positive when outside roll window
        assert days > 0
```

REPLACE with:

```python
    def test_days_until_roll(self):
        """days_until_roll returns correct count."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # Check that days_until_roll returns an integer
        days = provider.days_until_roll(as_of=date(2026, 2, 1))
        assert isinstance(days, int)
        # Should be positive when outside roll window
        assert days > 0

    def test_info_reports_the_roll_window_of_the_contract_it_is_serving(self):
        """The 2026-09-18 freeze, in one assertion.

        Pinned to ESU6 on the morning it stopped trading, the info object
        reported days_until_roll=84 - the calendar's number for ESZ6, which is
        not what this product was subscribed to. A dark product read as healthy.
        """
        provider = ActiveInstrumentProvider(
            roll_days=5, root_symbol="ES", contract_override="ESU6:CME"
        )

        info = provider.get_info(as_of=date(2026, 9, 18))

        assert info.symbol == "ESU6"
        assert info.days_until_roll == -7

    def test_info_reports_days_to_expiry_of_the_served_contract(self):
        provider = ActiveInstrumentProvider(
            roll_days=5, root_symbol="ES", contract_override="ESU6:CME"
        )

        info = provider.get_info(as_of=date(2026, 9, 18))

        assert info.days_to_expiry == 0

    def test_a_healthy_pinned_product_is_unchanged(self):
        """The control. GC has run pinned to its own front month since
        2026-08-03, so re-anchoring must not move a single number for it."""
        provider = ActiveInstrumentProvider(
            roll_days=5, contract_override="GCZ6:COMEX"
        )

        info = provider.get_info(as_of=date(2026, 9, 18))

        assert info.symbol == "GCZ6"
        assert info.days_until_roll == 35
        assert info.days_to_expiry == 68
```

Verify, and this is the RED state:

```
PYTHONPATH=src python -m pytest tests/test_active_instrument_routing.py -q
```

Expected: **3 failed**.
`test_info_reports_the_roll_window_of_the_contract_it_is_serving` fails on `assert 84 == -7`, which
is the defect stated as a number. The other two fail with
`AttributeError: 'ActiveInstrumentInfo' object has no attribute 'days_to_expiry'`. A run where the
first passes means B4 was written before B3 was committed.

#### B4 (green). Two lines in `_build_info`, one field, one boot line

FIND (exactly once at HEAD) in `src/booksmart/core/active_instrument.py`:

```python
    instrument: str  # Full instrument string, e.g., "GCJ6:COMEX"
    symbol: str  # Symbol only, e.g., "GCJ6"
    exchange: str  # Exchange only, e.g., "COMEX"
    contract: FuturesContract  # Full contract details
    is_override: bool  # True if using manual override
    days_until_roll: int  # Days until roll window begins
    source: str  # "override" | "bridge_push" | "bridge_pull" | "env" | "calendar"
```

REPLACE with:

```python
    instrument: str  # Full instrument string, e.g., "GCJ6:COMEX"
    symbol: str  # Symbol only, e.g., "GCJ6"
    exchange: str  # Exchange only, e.g., "COMEX"
    contract: FuturesContract  # Full contract details
    is_override: bool  # True if using manual override
    # Both are about ``contract`` above, the contract being SERVED, never about
    # the calendar's front month. A product serving an expired contract read
    # days_until_roll=84 on 2026-09-18 while its tape was already dead.
    days_until_roll: int  # Negative once inside the served contract's roll window
    days_to_expiry: int  # Negative once the served contract has stopped trading
    source: str  # "override" | "bridge_push" | "bridge_pull" | "env" | "calendar"
```

FIND (exactly once at HEAD) in `src/booksmart/core/active_instrument.py`:

```python
        return ActiveInstrumentInfo(
            instrument=instrument,
            symbol=symbol,
            exchange=exchange,
            contract=contract,
            is_override=(source == "override"),
            days_until_roll=self._calendar.days_until_roll(as_of),
            source=source,
        )
```

REPLACE with:

```python
        return ActiveInstrumentInfo(
            instrument=instrument,
            symbol=symbol,
            exchange=exchange,
            contract=contract,
            is_override=(source == "override"),
            days_until_roll=self._calendar.days_until_roll_for(contract, as_of),
            days_to_expiry=(contract.expiry_date - as_of).days,
            source=source,
        )
```

FIND (exactly once at HEAD) in `src/booksmart/main.py`:

```python
    logger.info(
        "Active instrument: %s seed=%s resolved=%s override=%s days_until_roll=%d",
        active_instrument,
        seed_source,
        instrument_info.source,
        instrument_info.is_override,
        instrument_info.days_until_roll,
    )
```

REPLACE with:

```python
    logger.info(
        "Active instrument: %s seed=%s resolved=%s override=%s expiry=%s "
        "days_to_expiry=%d days_until_roll=%d",
        active_instrument,
        seed_source,
        instrument_info.source,
        instrument_info.is_override,
        instrument_info.contract.expiry_date.isoformat(),
        instrument_info.days_to_expiry,
        instrument_info.days_until_roll,
    )
```

Verify:

```
PYTHONPATH=src python -m pytest tests/test_active_instrument_routing.py tests/test_contract_calendar.py -q
python -m ruff check --no-cache src/booksmart/core/active_instrument.py src/booksmart/main.py
```

Expected: all pass, `All checks passed!`. Then prove there is only one construction site for
`ActiveInstrumentInfo`, because a second one would need the same new argument:

```
git grep -n "ActiveInstrumentInfo(" -- src
```

Expected: exactly **one** hit, the `return` inside `_build_info` at
`src/booksmart/core/active_instrument.py:666`. If there is a second, it must be given the same
expression for `days_to_expiry`.

**H11: the command that used to sit here was `PYTHONPATH=src python -m pytest tests -q -k "instrument
or calendar or contract"`, measured at 37,181 ms.** Cline kills any command at 30,000 ms, so the
implementer would have got a timeout rather than a result, and the thing it was proving is a grep.
Do not restore it.

Mutations for B4:

| mutant | must fail |
|---|---|
| `days_until_roll_for(contract, as_of)` -> `days_until_roll(as_of)` (revert the anchor) | `test_info_reports_the_roll_window_of_the_contract_it_is_serving` |
| `(contract.expiry_date - as_of).days` -> `(contract.first_notice_date - as_of).days` | `test_info_reports_days_to_expiry_of_the_served_contract` for ES they are equal, so it must fail on the GC control `test_a_healthy_pinned_product_is_unchanged` (68 vs 42). **Mutate at the seam and check BOTH tests**: this is the mutant the ES case cannot see, because ES is cash-settled and its two dates coincide. |
| `days_until_roll_for(contract, as_of)` -> `days_until_roll_for(self._calendar.get_front_month(as_of), as_of)` | `test_info_reports_the_roll_window_of_the_contract_it_is_serving` |

#### B5 (red). The metric and the page

FIND (exactly once at HEAD) in `tests/test_monitoring.py`:

```python
    @pytest.mark.asyncio
    async def test_collect_cycle_exports_allocated_blocks(self):
```

REPLACE with:

```python
    @pytest.mark.asyncio
    async def test_collect_cycle_exports_the_served_contracts_expiry(self):
        """Nothing published the one fact that decides whether a product is alive.

        On 2026-09-18 ES and NQ served contracts that stopped trading that
        morning and no metric, no alert and no boot line said so.
        """
        svc, _, registry = self._make_service()

        with self._patch_db(market_open=False):
            await svc._collect_cycle()

        points = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert "contract.days_to_expiry" in points
        assert "contract.push_disagreement" in points
        # The positive control for the failure gauge below: on a good cycle it
        # is present and zero, so a collector that dies cannot look like one
        # that never ran.
        assert points["contract.metric_failed"] == 0.0

    @pytest.mark.asyncio
    async def test_a_contract_four_days_from_expiry_pages_at_critical(self):
        """Asserted through the bot, not through the shape of _THRESHOLDS.

        A test that reads the rule table agrees with that table whatever it
        says, which is the one thing an alert test must not do.
        """
        svc, bot, _ = self._make_service()
        now = datetime(2026, 9, 18, 12, 0, tzinfo=timezone.utc)

        # Twice: the first violating cycle only starts the sustain clock.
        await svc._evaluate_thresholds({"contract.days_to_expiry": 4.0}, now)
        await svc._evaluate_thresholds({"contract.days_to_expiry": 4.0}, now)

        bot.broadcast_monitoring.assert_called_once()
        assert bot.broadcast_monitoring.call_args[1]["severity"] == "CRITICAL"

    @pytest.mark.asyncio
    async def test_five_days_out_is_not_a_page(self):
        """The boundary. It is the only arm that pins the 5 rather than the
        direction, and it passes before the fix as well as after."""
        svc, bot, _ = self._make_service()
        now = datetime(2026, 9, 18, 12, 0, tzinfo=timezone.utc)

        await svc._evaluate_thresholds({"contract.days_to_expiry": 5.0}, now)
        await svc._evaluate_thresholds({"contract.days_to_expiry": 5.0}, now)

        bot.broadcast_monitoring.assert_not_called()

    @pytest.mark.asyncio
    async def test_the_expiry_page_does_not_repeat_every_ten_minutes(self):
        """DP7's 21600 s cooldown, pinned by behaviour.

        At the module default of 600 s this rule pages 144 times a day for the
        five days before every expiry, and an alert at that rate gets muted.
        """
        svc, bot, _ = self._make_service()
        now = datetime(2026, 9, 18, 12, 0, tzinfo=timezone.utc)

        await svc._evaluate_thresholds({"contract.days_to_expiry": 4.0}, now)
        await svc._evaluate_thresholds({"contract.days_to_expiry": 4.0}, now)
        await svc._evaluate_thresholds(
            {"contract.days_to_expiry": 4.0}, now + timedelta(seconds=3600)
        )

        bot.broadcast_monitoring.assert_called_once()

    @pytest.mark.asyncio
    async def test_a_push_disagreement_is_visible_while_a_pin_is_set(self):
        """The pin is the case this alert exists for (DF8).

        The bridge said GCG7, the served contract said GCZ6, and the only trace
        was one INFO line nobody reads on a Friday. All three products are
        pinned through phases A and B, so a check that cannot fire under a pin
        cannot fire at all.
        """
        svc, _, registry = self._make_service()
        provider = ActiveInstrumentProvider(
            roll_days=5, contract_override="GCZ6:COMEX"
        )
        provider.prime_initial_instrument("GCZ6:COMEX")
        # Private call in ARRANGE, never in an assert: this is the bridge push
        # arriving, and driving it through the real handler is what makes the
        # gauge below evidence rather than a restatement of the setup.
        provider._on_feed_front_month_change("GC", "COMEX", "GCZ6", "GCG7")

        with self._patch_db(market_open=False), patch(
            "booksmart.core.active_instrument.get_active_instrument_provider",
            return_value=provider,
        ):
            await svc._collect_cycle()

        points = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert points["contract.push_disagreement"] == 1.0

    @pytest.mark.asyncio
    async def test_the_disagreement_clears_when_the_bridge_agrees_again(self):
        """No latch (DF8). A gauge that only ever goes up is a log line."""
        svc, _, registry = self._make_service()
        provider = ActiveInstrumentProvider(
            roll_days=5, contract_override="GCZ6:COMEX"
        )
        provider.prime_initial_instrument("GCZ6:COMEX")
        provider._on_feed_front_month_change("GC", "COMEX", "GCZ6", "GCG7")
        provider._on_feed_front_month_change("GC", "COMEX", "GCG7", "GCZ6")

        with self._patch_db(market_open=False), patch(
            "booksmart.core.active_instrument.get_active_instrument_provider",
            return_value=provider,
        ):
            await svc._collect_cycle()

        points = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert points["contract.push_disagreement"] == 0.0

    @pytest.mark.asyncio
    async def test_a_contract_check_that_throws_is_loud(self):
        """DF10. The outage was a contract fact nobody could see; a collector
        that dies quietly is the same failure one layer up."""
        svc, _, registry = self._make_service()

        with self._patch_db(market_open=False), patch(
            "booksmart.core.active_instrument.get_active_instrument_provider",
            side_effect=RuntimeError("provider gone"),
        ):
            await svc._collect_cycle()

        points = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
        assert points["contract.metric_failed"] == 1.0
        assert "contract.days_to_expiry" not in points

    @pytest.mark.asyncio
    async def test_a_failed_contract_check_pages_at_critical(self):
        """Loud means it reaches the operator, not that it reaches a gauge.

        The arm above pins the gauge. Without this one, DF10's "fail loud" is
        satisfied by a number nobody is watching.
        """
        svc, bot, _ = self._make_service()
        now = datetime(2026, 9, 18, 12, 0, tzinfo=timezone.utc)

        await svc._evaluate_thresholds({"contract.metric_failed": 1.0}, now)
        await svc._evaluate_thresholds({"contract.metric_failed": 1.0}, now)

        bot.broadcast_monitoring.assert_called_once()
        assert bot.broadcast_monitoring.call_args[1]["severity"] == "CRITICAL"

    @pytest.mark.asyncio
    async def test_collect_cycle_exports_allocated_blocks(self):
```

The test module needs these names in scope: `ActiveInstrumentProvider`, `patch`, `datetime`,
`timezone` and `timedelta`. Add what is missing beside the existing imports rather than rewriting an
existing import line:

```python
from booksmart.core.active_instrument import ActiveInstrumentProvider
```

Verify, and this is the RED state:

```
PYTHONPATH=src python -m pytest tests/test_monitoring.py -q -k "contract or disagreement or expiry_page or days_out"
```

Expected, measured in a scratch worktree on 2026-09-19 at `6a137f5e` with the block above pasted
verbatim out of this plan:

```
FF.FFFFF                                                                 [100%]
7 failed, 1 passed, 106 deselected in 0.68s
```

Which arm is which:

- `test_collect_cycle_exports_the_served_contracts_expiry` fails on
  `assert "contract.days_to_expiry" in points`.
- `test_a_contract_four_days_from_expiry_pages_at_critical` fails on
  `AssertionError: Expected 'broadcast_monitoring' to have been called once. Called 0 times.`
  There is no `contract.days_to_expiry` rule at HEAD, so `_evaluate_thresholds` skips the key.
- `test_the_expiry_page_does_not_repeat_every_ten_minutes` fails the same way, 0 calls.
- `test_a_push_disagreement_is_visible_while_a_pin_is_set` fails on
  `KeyError: 'contract.push_disagreement'`.
- `test_the_disagreement_clears_when_the_bridge_agrees_again` fails on the same `KeyError`.
- `test_a_contract_check_that_throws_is_loud` fails on `KeyError: 'contract.metric_failed'`.
- `test_a_failed_contract_check_pages_at_critical` fails on
  `AssertionError: Expected 'broadcast_monitoring' to have been called once. Called 0 times.`
- `test_five_days_out_is_not_a_page` **passes**, and is expected to. It is the boundary control:
  nothing pages at 5 before the fix and nothing pages at 5 after it, which is what makes it the
  only arm that pins the number rather than the direction.

The function-local import inside `_collect_contract_metric` (B6) is what makes the provider
patchable at `booksmart.core.active_instrument.get_active_instrument_provider`. Keep it local; a
module-level import would bind the name into `monitoring.service` and the patch above would miss.

#### B6 (green). The collector, the two rules, and the per-rule cooldown

FIND (exactly once at HEAD) in `src/booksmart/core/active_instrument.py`:

```python
        self._listeners: list[InstrumentChangeListener] = []
        self._last_instrument: str | None = None
        self._confirmed_at: datetime | None = None
```

REPLACE with:

```python
        self._listeners: list[InstrumentChangeListener] = []
        self._last_instrument: str | None = None
        self._confirmed_at: datetime | None = None
        # Last bridge push that named a contract other than the confirmed one.
        # Observability only, same as the handler that sets it (D9); monitoring
        # PULLS it, so this class gains no dependency on monitoring.
        self.last_push_disagreement: tuple[str, str] | None = None
```

FIND (exactly once at HEAD) in `src/booksmart/core/active_instrument.py`. This block is bigger than
it needs to be for the one line that changes, and that is DF8: the recording has to move **above**
the override return, so the FIND has to carry both returns.

```python
        if self._override:
            logger.info(
                "active_instrument.push_ignored_override: %s/%s %s->%s "
                "(override=%s)",
                symbol, exchange, old, new, self._override,
            )
            return

        new_instrument = f"{new}:{exchange}"
        if self._last_instrument is not None and self._last_instrument != new_instrument:
            # The one worth reading in a log: the bridge has moved on and the
            # gate has not agreed. Either the crossover has not happened yet,
            # or the gate is not running.
            logger.info(
                "active_instrument.push_disagrees_with_confirmed: %s (bridge) "
                "vs %s (confirmed)",
                new_instrument, self._last_instrument,
            )
            return
```

REPLACE with:

```python
        new_instrument = f"{new}:{exchange}"
        disagrees = (
            self._last_instrument is not None and self._last_instrument != new_instrument
        )
        # Recorded BEFORE the override return (DF8): a stale pin is exactly the
        # case this exists for, and every product is pinned in phases A and B.
        # No latch - it clears the moment the bridge agrees again.
        self.last_push_disagreement = (
            (new_instrument, self._last_instrument) if disagrees else None
        )

        if self._override:
            logger.info(
                "active_instrument.push_ignored_override: %s/%s %s->%s "
                "(override=%s)",
                symbol, exchange, old, new, self._override,
            )
            return

        if disagrees:
            # The one worth reading in a log: the bridge has moved on and the
            # gate has not agreed. Either the crossover has not happened yet,
            # or the gate is not running.
            logger.info(
                "active_instrument.push_disagrees_with_confirmed: %s (bridge) "
                "vs %s (confirmed)",
                new_instrument, self._last_instrument,
            )
            return
```

Both `return`s stay exactly where they were, and `commit_roll` is still the only thing that moves a
contract. All that moved is the bookkeeping. The pair-filter at `active_instrument.py:597` is still
ahead of everything here, so a push for another product's symbol records nothing.

FIND (exactly once at HEAD) in `src/booksmart/monitoring/service.py`:

```python
_THRESHOLDS: list[dict] = [
    {
        "key": "process.memory_mb",
        "op": "gt",
        "value": 1500,
        "severity": "WARNING",
        "template": "Memory high: {value:.0f} MB",
    },
```

REPLACE with:

```python
_THRESHOLDS: list[dict] = [
    {
        # 5 = GCContractCalendar.DEFAULT_ROLL_DAYS, so the page and the roll
        # window agree by construction. 21600s not the module default 600s,
        # which would page 144 times a day for the five days before an expiry.
        "key": "contract.days_to_expiry",
        "op": "lt",
        "value": 5,
        "sustain": 0,
        "cooldown": 21600,
        "severity": "CRITICAL",
        "template": (
            "CONTRACT EXPIRING: the served contract has {value:.0f} day(s) left "
            "and nothing has rolled it. When it stops trading this product goes "
            "dark and keeps reporting healthy. Check the boot line's "
            "days_until_roll and either arm the roll gate or pin the successor."
        ),
    },
    {
        # sustain 0 (DF10): a check that raises is broken now, and it is the
        # check the rule above depends on, so it cannot page quietly.
        "key": "contract.metric_failed",
        "op": "eq",
        "value": 1,
        "sustain": 0,
        "cooldown": 21600,
        "severity": "CRITICAL",
        "template": (
            "The contract expiry check is itself failing, so the CONTRACT "
            "EXPIRING page cannot fire. The traceback is in the logs under "
            "monitoring.contract_metric_failed."
        ),
    },
    {
        # The module's 120s sustain is kept here on purpose: the bridge
        # disagreeing for one 30s cycle mid-roll is normal, four running is not.
        "key": "contract.push_disagreement",
        "op": "eq",
        "value": 1,
        "cooldown": 21600,
        "severity": "WARNING",
        "template": (
            "The bridge is pushing a different front month from the confirmed "
            "contract. Observability only since D9, so nothing acted on it. "
            "Check whether the roll gate is running."
        ),
    },
    {
        "key": "process.memory_mb",
        "op": "gt",
        "value": 1500,
        "severity": "WARNING",
        "template": "Memory high: {value:.0f} MB",
    },
```

Three rules, not two, and the sustain values differ on purpose. `"sustain": 0` is the house idiom
for a fact that cannot flap: `service.py` already uses it seven times, at `:151`, `:166`, `:196`,
`:230`, `:255`, `:268` and `:281`. A days-to-expiry count is a calendar subtraction, so waiting
`_SUSTAINED_SECONDS` (120, `service.py:285`) for it to "hold" only delays the page by four cycles. A
bridge disagreement genuinely can flap for a cycle, so that one keeps the default.

FIND (exactly once at HEAD) in `src/booksmart/monitoring/service.py`:

```python
                # Check cooldown
                last_fired = self._alert_cooldown.get(state_key)
                if last_fired and (now - last_fired).total_seconds() < _COOLDOWN_SECONDS:
                    continue
```

REPLACE with:

```python
                # Check cooldown. Per-rule, because a daily-cadence fact on the
                # module default pages 144 times a day and gets the rule muted.
                last_fired = self._alert_cooldown.get(state_key)
                cooldown = rule.get("cooldown", _COOLDOWN_SECONDS)
                if last_fired and (now - last_fired).total_seconds() < cooldown:
                    continue
```

FIND (exactly once at HEAD) in `src/booksmart/monitoring/service.py`:

```python
        self._collect_recorder_metric()
        await self._collect_db_metric(now)
        self._registry.set_gauge("heartbeat.alive", 1.0)
```

REPLACE with:

```python
        self._collect_recorder_metric()
        self._collect_contract_metric(now)
        await self._collect_db_metric(now)
        self._registry.set_gauge("heartbeat.alive", 1.0)
```

FIND (exactly once at HEAD) in `src/booksmart/monitoring/service.py`:

```python
    def _collect_recorder_metric(self) -> None:
```

REPLACE with:

```python
    def _collect_contract_metric(self, now: datetime) -> None:
        """Publish the SERVED contract's expiry, pulled from the provider.

        Pulled rather than pushed: there is no global monitoring accessor, and
        making the provider depend on monitoring to raise one alert is the wrong
        direction. Not filtered by market hours on purpose - the 2026-09-18
        freeze's roll window opened on a Friday a week earlier.
        """
        from ..core.active_instrument import get_active_instrument_provider

        try:
            provider = get_active_instrument_provider()
            info = provider.get_info(as_of=now.date())
        except (RuntimeError, AttributeError, KeyError, ValueError):
            # DF10: a silent except here would hide the outage a second time.
            logger.warning("monitoring.contract_metric_failed", exc_info=True)
            self._registry.set_gauge("contract.metric_failed", 1.0)
            return
        self._registry.set_gauge("contract.metric_failed", 0.0)
        self._registry.set_gauge("contract.days_to_expiry", float(info.days_to_expiry))
        self._registry.set_gauge(
            "contract.push_disagreement",
            1.0 if provider.last_push_disagreement is not None else 0.0,
        )

    def _collect_recorder_metric(self) -> None:
```

Three things about that `except`, each of which a round-2 reviewer will otherwise ask about.

**The narrowing is safe because the caller already catches the rest.** `_collect_loop` wraps every
`_collect_cycle()` in `except Exception: logger.exception("monitoring.cycle_error")`
(`service.py:499-503`), so an exception type outside the four named here does not kill monitoring; it
lands in a louder log than the one being replaced. The four are the realistic set: `RuntimeError`
from an uninitialised singleton, `AttributeError` from a provider built by an older image,
`KeyError`/`ValueError` from the symbol parse inside `_build_info`.

**Setting `contract.metric_failed` to 0.0 on success is load-bearing, not symmetry.**
`_evaluate_thresholds` skips an absent key with a bare `continue` at `service.py:1123-1125`, and
`service.py:567` records that this deliberately does **not** clear the rule's sustain state. A gauge
that is published only on failure therefore leaves its own alert state armed after the fault clears.
Publishing 0.0 is what makes the CRITICAL self-clearing.

**`contract.days_to_expiry` stays absent on failure.** Publishing a sentinel such as `-1` would make
one alert mean two different things with two different operator actions, which is the reason DF10's
mechanism is a second gauge at all (DP14).

Verify:

```
PYTHONPATH=src python -m pytest tests/test_monitoring.py tests/test_active_instrument_routing.py -q
python -m ruff check --no-cache src/booksmart/monitoring/service.py src/booksmart/core/active_instrument.py
```

Expected: all pass, `All checks passed!`. The whole-suite run belongs to the dispatching session,
not to a 30 s implementer command.

Mutations for B6:

| mutant | must fail |
|---|---|
| delete `self._collect_contract_metric(now)` from `_collect_cycle` | `test_collect_cycle_exports_the_served_contracts_expiry` |
| `"value": 5` -> `"value": 4` on the expiry rule | `test_a_contract_four_days_from_expiry_pages_at_critical` (4.0 is no longer `< 4`) |
| `"value": 5` -> `"value": 6` on the expiry rule | `test_five_days_out_is_not_a_page`. This is the arm that gives the boundary control a kill of its own, so it is not a test that can only ever pass. |
| `"op": "lt"` -> `"op": "gt"` on the expiry rule | `test_a_contract_four_days_from_expiry_pages_at_critical` |
| `"severity": "CRITICAL"` -> `"WARNING"` on the expiry rule | the same test; this is the mutant that matters, because a WARNING does not reach the `monitoring_critical` topic (`telegram/bot.py:685`) |
| delete `"sustain": 0` from the expiry rule | `test_a_contract_four_days_from_expiry_pages_at_critical`. Both of its cycles carry the same `now`, so the module's 120 s default is never satisfied and the page never fires. |
| `rule.get("cooldown", _COOLDOWN_SECONDS)` -> `_COOLDOWN_SECONDS` | `test_the_expiry_page_does_not_repeat_every_ten_minutes`. Its third cycle is `now + 3600 s`, which clears a 600 s cooldown and is inside a 21600 s one, so the per-rule lookup is the only thing keeping the call count at 1. |
| move `self.last_push_disagreement = ...` back below the `if self._override:` return | `test_a_push_disagreement_is_visible_while_a_pin_is_set`. This is DF8 in one mutant: every product carries a pin through phases A and B, so a recording after that return can never fire. |
| `(new_instrument, self._last_instrument) if disagrees else None` -> `... if disagrees else self.last_push_disagreement` | `test_the_disagreement_clears_when_the_bridge_agrees_again`. That is the latch DF8 refused, and nothing else in the suite sees it. |
| `1.0 if provider.last_push_disagreement is not None else 0.0` -> `0.0` | `test_a_push_disagreement_is_visible_while_a_pin_is_set`. `test_collect_cycle_exports_the_served_contracts_expiry` SURVIVES this one by design, because the key is published either way - that is why the two disagreement arms exist, and reporting only the first test would have passed a blind gauge. |
| `self._registry.set_gauge("contract.metric_failed", 1.0)` -> `0.0` | `test_a_contract_check_that_throws_is_loud` |
| delete `self._registry.set_gauge("contract.metric_failed", 0.0)` from the success path | `test_collect_cycle_exports_the_served_contracts_expiry` |
| delete the whole `contract.metric_failed` rule from `_THRESHOLDS` | `test_a_failed_contract_check_pages_at_critical` |
| `except (RuntimeError, AttributeError, KeyError, ValueError)` -> `except (AttributeError, KeyError, ValueError)` | `test_a_contract_check_that_throws_is_loud`. The `RuntimeError` then escapes `_collect_cycle` and the test errors rather than asserting, which is a kill; it is what pins the narrowed tuple as a deliberate list rather than decoration. |

### Phase C - a durable roll for every product (DF3)

**C depends on B2**, and on nothing else. B2 extracts `roll_start(contract)` out of `days_until_roll`,
and C is the second caller of that primitive. Run C after B or the FIND blocks below will not match.

**Two arms, because the three products fail differently, and DP9 explains why one arm cannot cover
both.** ES and NQ get a **calendar deadline**: every month in `EQUITY_CONTRACT_MONTHS` is a month
they actually trade, so reaching the served contract's own roll window is sufficient evidence on its
own. GC does not get one, because `GC_CONTRACT_MONTHS` lists October and the GC tape has never
carried an October contract (W13), so a deadline would roll gold onto a month nobody trades. What GC
gets instead is **tolerance of a deleted contract** in the volume path: W7's deadlock, where the
confirmed leg's history fetch comes back `error` because Rithmic has dropped the expired month, and
`run` stands down before it ever asks about the candidate. Both arms are needed. Neither is the
other's fallback.

The deadline arm also skips the fetch entirely, so on ES and NQ it walks around W7 rather than
through it. That is a property, not a coincidence: the one product whose contract the plant is most
likely to have deleted is the one that has been stranded on it.

**Declared limitation, stated here rather than discovered later.** The deadline rolls to
`get_next_contract(served)`, one contract per run, not to the calendar's front month. A product
three contracts stale therefore takes three runs (startup, then 21:15 UTC daily) to catch up. That
is deliberate: the alternative jumps an arbitrary distance on one calendar read, and the boot seed
already owns the cold-start case. Today's actual gap is one contract, so this costs nothing now.

#### C1 (red). A contract past its own roll window rolls with no volume evidence at all

FIND (exactly once at HEAD) in `tests/test_roll_gate.py`:

```python
@pytest.mark.parametrize("root", ["GC", "ES", "NQ"])
async def test_the_gate_reads_its_root_from_the_provider(root):
    """Three products share one image, so nothing in the gate may name a product."""
    provider = ActiveInstrumentProvider(root_symbol=root)
    front = provider.calendar.get_front_month(TODAY)
    provider.prime_initial_instrument(f"{front.symbol}:{provider.exchange}")
    candidate = provider.calendar.get_next_contract(front).symbol
    fetcher = _FakeFetcher(
        {front.symbol: {D1: 100, D2: 100}, candidate: {D1: 200, D2: 200}}
    )
    store = _FakeStore()

    rolled = await RollGate(provider, store=store, fetcher=fetcher).run(_now())

    assert rolled == f"{candidate}:{provider.exchange}"
    assert store.saved == [(root, f"{candidate}:{provider.exchange}", "volume_crossover")]
```

REPLACE with (the original test, unchanged, then the new block appended after it):

```python
@pytest.mark.parametrize("root", ["GC", "ES", "NQ"])
async def test_the_gate_reads_its_root_from_the_provider(root):
    """Three products share one image, so nothing in the gate may name a product."""
    provider = ActiveInstrumentProvider(root_symbol=root)
    front = provider.calendar.get_front_month(TODAY)
    provider.prime_initial_instrument(f"{front.symbol}:{provider.exchange}")
    candidate = provider.calendar.get_next_contract(front).symbol
    fetcher = _FakeFetcher(
        {front.symbol: {D1: 100, D2: 100}, candidate: {D1: 200, D2: 200}}
    )
    store = _FakeStore()

    rolled = await RollGate(provider, store=store, fetcher=fetcher).run(_now())

    assert rolled == f"{candidate}:{provider.exchange}"
    assert store.saved == [(root, f"{candidate}:{provider.exchange}", "volume_crossover")]


# DP9: the calendar as DEADLINE. These carry their own dates rather than TODAY,
# because TODAY (2026-08-18) has no product inside its served contract's roll
# window and the whole arm would be unreachable from it.

SEP_ROLL_OPEN = date(2026, 9, 11)   # ESU6/NQU6 roll window opens
SEP_STRANDED = date(2026, 9, 21)    # the Monday ES and NQ were dark
# The REPO calendar's roll window for GCZ6 opens here. COMEX first notice for
# GCZ6 is 2026-11-30, so this date is the repo's own opinion, about five weeks
# early by construction, and it is what the gate reads.
GC_DEADLINE_DAY = date(2026, 10, 23)


def _at(day: date) -> datetime:
    """The gate's own cron hour on a named day."""
    return datetime(day.year, day.month, day.day, 21, 15, tzinfo=timezone.utc)


def _dead_history(*symbols: str) -> _PerSymbolStatusFetcher:
    """Every symbol answers ``error``: W7's shape once the plant drops a month."""
    return _PerSymbolStatusFetcher({s: ({}, "error") for s in symbols})


@pytest.mark.parametrize("day", [SEP_ROLL_OPEN, SEP_STRANDED])
@pytest.mark.parametrize("root", ["ES", "NQ"])
async def test_an_index_contract_inside_its_own_roll_window_rolls_with_no_volume(root, day):
    """The 2026-09-18 freeze made impossible, on both of the dates that matter.

    ES and NQ sat on ESU6/NQU6 while the calendar had said roll since 09-11, because
    the only thing that could move them was a volume crossover and nothing asked the
    calendar. The assertion that pins the arm is ``fetcher.calls == []``: a gate that
    rolled here off volume would satisfy an assertion on the outcome alone.

    Both dates are load-bearing and they kill different mutants. 09-11 IS the roll
    start, so it is the only date that can tell ``today < roll_start`` from
    ``today <= roll_start``. 09-21 is past expiry, where the calendar's own front
    month has already moved to Z6 and is nowhere near ITS roll window, so it is the
    only date that can tell an anchor on the SERVED contract from an anchor on the
    front month - which is exactly the confusion that shipped the "84 days" field.

    The fetcher answers ``error`` on every symbol, which is W7 on an index product:
    once the plant drops the expired month there is no usable volume anywhere, so
    the roll below is only reachable by not asking. That is stronger than an empty
    fetcher, which a gate could still read as a usable zero.
    """
    provider = ActiveInstrumentProvider(root_symbol=root)
    served = provider.calendar.contract_for_symbol(f"{root}U6", as_of=day)
    provider.prime_initial_instrument(f"{served.symbol}:{provider.exchange}")
    assert provider.calendar.roll_start(served) <= day, (
        "premise: the served contract must already be inside its own roll window"
    )
    fetcher = _dead_history(f"{root}U6", f"{root}Z6")
    store = _FakeStore()

    rolled = await RollGate(provider, store=store, fetcher=fetcher).run(_at(day))

    assert rolled == f"{root}Z6:{provider.exchange}"
    assert fetcher.calls == []
    assert store.saved == [(root, f"{root}Z6:{provider.exchange}", "calendar_deadline")]


@pytest.mark.parametrize("root", ["ES", "NQ"])
async def test_an_unusable_fetch_on_a_live_index_contract_still_stands_down(root):
    """The control, and it is why the deadline is gated on the roll window.

    Under-reporting volume on the confirmed contract rolls EARLY, which is the
    failure the gate exists to prevent. A contract that is nowhere near its own roll
    window and whose history came back unusable is still no answer, however
    convenient an answer would be. ESZ6/NQZ6 on 09-21 is exactly that: it is the
    contract the products roll ONTO, and its own window does not open until 12-11.
    """
    provider = ActiveInstrumentProvider(root_symbol=root)
    served = provider.calendar.contract_for_symbol(f"{root}Z6", as_of=SEP_STRANDED)
    provider.prime_initial_instrument(f"{served.symbol}:{provider.exchange}")
    assert SEP_STRANDED < provider.calendar.roll_start(served), (
        "premise: the served contract must be OUTSIDE its own roll window"
    )
    fetcher = _dead_history(f"{root}Z6", f"{root}H7")
    store = _FakeStore()

    result = await RollGate(provider, store=store, fetcher=fetcher).run(_at(SEP_STRANDED))

    assert result is None
    assert store.saved == []
    assert fetcher.calls == [f"{root}Z6"], (
        "and it must stand down BEFORE the second round trip, which is what makes "
        "this cheap rather than merely correct"
    )


async def test_gold_does_not_roll_on_a_calendar_deadline():
    """The exclusion, and it is measured rather than cautious.

    GC_CONTRACT_MONTHS lists October and the GC tape has only ever carried GCM6,
    GCQ6 and GCZ6, so a deadline on gold would roll it onto a contract nobody
    trades. GCZ6 is inside its own roll window on this date, so a gate that applied
    the deadline everywhere would roll here.

    The fetch assertion is what makes this more than "it did not roll": GC must fall
    THROUGH to the volume path, and a gate that had simply stopped working would
    satisfy the return-value assertion just as well.
    """
    provider = _primed("GCZ6:COMEX")
    served = provider.calendar.contract_for_symbol("GCZ6", as_of=GC_DEADLINE_DAY)
    assert provider.calendar.roll_start(served) <= GC_DEADLINE_DAY, (
        "premise: GCZ6 must be inside its own roll window on this date"
    )
    fetcher = _FakeFetcher({})
    store = _FakeStore()

    assert await RollGate(
        provider, store=store, fetcher=fetcher
    ).run(_at(GC_DEADLINE_DAY)) is None
    assert fetcher.calls == ["GCZ6", "GCG7"]
    assert store.saved == []
```

Verify (this is the RED step, so it must FAIL). **B2 has to be in before this runs**, because
`roll_start` is the primitive B2 extracts; without it every arm errors on `AttributeError:
'EquityIndexContractCalendar' object has no attribute 'roll_start'` and the run says nothing about
the deadline.

```
PYTHONPATH=src python -m pytest tests/test_roll_gate.py -q -k "deadline or roll_window or unusable_fetch"
```

Expected, measured in a scratch worktree on 2026-09-19 at `6a137f5e` with B2 and this block applied
from the text above:

```
4 failed, 3 passed, 34 deselected in 1.03s
```

The four failures are the four parametrisations of
`test_an_index_contract_inside_its_own_roll_window_rolls_with_no_volume`, each on
`assert None == 'ESZ6:CME'` or `assert None == 'NQZ6:CME'`, with
`roll_gate.fetch_unusable symbol=ESU6 status=error` in the captured log above the assertion. That
log line is W7 happening in the red run: the gate asks the plant about a month it has dropped, gets
`error`, and stands down, which is exactly the state ES and NQ were in.

The **three passes are expected and are guards rather than requirements**, so say so in the commit
message. `test_an_unusable_fetch_on_a_live_index_contract_still_stands_down` (two arms) and
`test_gold_does_not_roll_on_a_calendar_deadline` all pass before the fix, because a gate with no
deadline arm at all trivially satisfies "did not roll". They are committed red alongside the others
because they are the arms that stop C2 from over-applying, and a guard written after the fix is a
guard written to agree with it. Commit this alone.

#### C2 (green). One calendar fact, one source name, one branch

FIND (exactly once at HEAD) in `src/booksmart/core/contract_state.py`:

```python
# Written by the roll gate rather than by the boot seed. It is the only source
# that means "the tape was measured and it disagreed with where we were".
CONTRACT_SOURCE_CROSSOVER = "volume_crossover"
```

REPLACE with:

```python
# Written by the roll gate rather than by the boot seed. It is the only source
# that means "the tape was measured and it disagreed with where we were".
CONTRACT_SOURCE_CROSSOVER = "volume_crossover"

# Also the roll gate, and the tape was NOT measured: the served contract reached
# its own roll window, past which no crossover can be observed on it at all.
CONTRACT_SOURCE_DEADLINE = "calendar_deadline"
```

No migration. `ActiveContractModel.source` is `Column(Text, nullable=False)` with no enum and no
check constraint (`src/booksmart/core/models.py:719`), so a new value is a new string and nothing
else.

FIND (exactly once at HEAD) in `src/booksmart/core/contract_calendar.py`:

```python
    def __init__(
        self,
        root: str,
        exchange: str,
        contract_months: tuple[int, ...],
        roll_days: int = 5,
    ) -> None:
```

REPLACE with:

```python
    # Whether reaching the roll window is on its own enough to roll. False because
    # a month in ``contract_months`` is not automatically a month the platform is
    # served: GC lists October and its tape has only carried M/Q/Z. Plan DP9.
    ROLLS_ON_CALENDAR_DEADLINE: ClassVar[bool] = False

    def __init__(
        self,
        root: str,
        exchange: str,
        contract_months: tuple[int, ...],
        roll_days: int = 5,
    ) -> None:
```

`ClassVar` is already imported in this module (it is used at `:485`), so no import edit.

FIND (exactly once at HEAD) in `src/booksmart/core/contract_calendar.py`:

```python
    EQUITY_MONTH_CODES: ClassVar[tuple[str, ...]] = ("H", "M", "U", "Z")

    # ES/NQ contract months (quarterly)
    EQUITY_CONTRACT_MONTHS: ClassVar[tuple[int, ...]] = (3, 6, 9, 12)
```

REPLACE with:

```python
    EQUITY_MONTH_CODES: ClassVar[tuple[str, ...]] = ("H", "M", "U", "Z")

    # Every quarterly month is one ES and NQ actually trade, so the roll window is
    # a safe deadline. The base class says why GC's is not.
    ROLLS_ON_CALENDAR_DEADLINE: ClassVar[bool] = True

    # ES/NQ contract months (quarterly)
    EQUITY_CONTRACT_MONTHS: ClassVar[tuple[int, ...]] = (3, 6, 9, 12)
```

FIND (exactly once at HEAD) in `src/booksmart/core/roll_gate.py`:

```python
from booksmart.core.contract_state import CONTRACT_SOURCE_CROSSOVER
```

REPLACE with:

```python
from booksmart.core.contract_state import (
    CONTRACT_SOURCE_CROSSOVER,
    CONTRACT_SOURCE_DEADLINE,
)
```

FIND (exactly once at HEAD) in `src/booksmart/core/roll_gate.py`:

```python
        start = now - timedelta(days=self._lookback_days)
        confirmed_volume = await self._daily_volume(confirmed_symbol, start, now)
        if confirmed_volume is None:
            return None
        candidate_volume = await self._daily_volume(candidate.symbol, start, now)
        if candidate_volume is None:
            return None

        if not crossover_confirmed(
            confirmed_volume, candidate_volume, today=today, sessions=self._sessions
        ):
            return None
```

REPLACE with:

```python
        # DP9. The calendar is the DEADLINE and volume is the OPTIMISER. A crossover
        # rolls early; reaching the served contract's own roll window rolls whatever
        # the volume says, because past it no crossover can be observed on it again.
        if self._deadline_reached(calendar, confirmed_symbol, today):
            source = CONTRACT_SOURCE_DEADLINE
        else:
            source = CONTRACT_SOURCE_CROSSOVER
            start = now - timedelta(days=self._lookback_days)
            confirmed_volume = await self._daily_volume(confirmed_symbol, start, now)
            if confirmed_volume is None:
                return None
            candidate_volume = await self._daily_volume(candidate.symbol, start, now)
            if candidate_volume is None:
                return None

            if not crossover_confirmed(
                confirmed_volume, candidate_volume, today=today, sessions=self._sessions
            ):
                return None
```

FIND (exactly once at HEAD) in `src/booksmart/core/roll_gate.py`:

```python
        new_instrument = f"{candidate.symbol}:{provider.exchange}"
        rolled = provider.commit_roll(new_instrument, source=CONTRACT_SOURCE_CROSSOVER)
```

REPLACE with:

```python
        new_instrument = f"{candidate.symbol}:{provider.exchange}"
        rolled = provider.commit_roll(new_instrument, source=source)
```

FIND (exactly once at HEAD) in `src/booksmart/core/roll_gate.py`:

```python
        await self._store.save(
            provider.root_symbol, new_instrument, source=CONTRACT_SOURCE_CROSSOVER
        )
        logger.info(
            "roll_gate.rolled root=%s from=%s to=%s sessions=%d",
            provider.root_symbol, confirmed_instrument, new_instrument, self._sessions,
        )
```

REPLACE with:

```python
        await self._store.save(
            provider.root_symbol, new_instrument, source=source
        )
        logger.info(
            "roll_gate.rolled root=%s from=%s to=%s source=%s sessions=%d",
            provider.root_symbol, confirmed_instrument, new_instrument, source,
            self._sessions,
        )
```

FIND (exactly once at HEAD) in `src/booksmart/core/roll_gate.py`:

```python
    async def _daily_volume(
        self, symbol: str, start: datetime, end: datetime
    ) -> dict[date, int] | None:
```

REPLACE with:

```python
    def _deadline_reached(self, calendar, confirmed_symbol: str, today: date) -> bool:
        """Whether the SERVED contract has reached its own roll window.

        Anchored on the served contract and never on the calendar's front month:
        once the front month has moved on, the calendar is describing a contract
        nobody is subscribed to, which is how ES and NQ reported 84 days to roll
        while serving a contract that had stopped trading.
        """
        if not calendar.ROLLS_ON_CALENDAR_DEADLINE:
            return False
        try:
            served = calendar.contract_for_symbol(confirmed_symbol, as_of=today)
        except (ValueError, KeyError):
            logger.warning(
                "roll_gate.deadline_unresolved symbol=%s", confirmed_symbol,
                exc_info=True,
            )
            return False
        roll_start = calendar.roll_start(served)
        if today < roll_start:
            return False
        logger.info(
            "roll_gate.deadline symbol=%s roll_start=%s today=%s",
            confirmed_symbol, roll_start, today,
        )
        return True

    async def _daily_volume(
        self, symbol: str, start: datetime, end: datetime
    ) -> dict[date, int] | None:
```

Verify:

```
PYTHONPATH=src python -m pytest tests/test_roll_gate.py tests/test_contract_calendar.py -q
python -m ruff check --no-cache src/booksmart/core/roll_gate.py src/booksmart/core/contract_calendar.py src/booksmart/core/contract_state.py
```

Expected, measured in the same scratch worktree on 2026-09-19 with B2, C1 and C2 applied:

```
68 passed in 0.95s
All checks passed!
```

That is C1's four failures turned green and every pre-existing test in both files still passing,
which is the behaviour-preservation proof for the restructure: each of the older gate tests runs a
product whose served contract is outside its own roll window, so all of them still take the `else`
branch. It is also the measurement that closes W7 for ES and NQ: C1's fetcher answers `error` on
every symbol, so a roll is only reachable by not fetching at all.

Mutations for C2:

| mutant | must fail |
|---|---|
| `ROLLS_ON_CALENDAR_DEADLINE: ClassVar[bool] = False` on the base -> `True` | `test_gold_does_not_roll_on_a_calendar_deadline` |
| delete the `ROLLS_ON_CALENDAR_DEADLINE = True` override on `EquityIndexContractCalendar` | `test_an_index_contract_inside_its_own_roll_window_rolls_with_no_volume` (all four) |
| delete `if not calendar.ROLLS_ON_CALENDAR_DEADLINE: return False` | `test_gold_does_not_roll_on_a_calendar_deadline` |
| `if today < roll_start` -> `if today <= roll_start` | the index test on the `SEP_ROLL_OPEN` arm only. That arm exists for this mutant: 09-11 is the boundary and no other date can see it. |
| delete `if today < roll_start: return False` outright | `test_an_unusable_fetch_on_a_live_index_contract_still_stands_down`, both arms. The mutant above only shifts the boundary by a day; this one removes it, and the control is the only arm that sees a product 81 days OUTSIDE its window. |
| `calendar.contract_for_symbol(confirmed_symbol, as_of=today)` -> `calendar.get_front_month(today)` | the index test on the `SEP_STRANDED` arm only. On 09-11 the front month IS ESU6 and the mutant still rolls; on 09-21 it is ESZ6, whose roll start is 2026-12-11, so the mutant stands down. |
| `source = CONTRACT_SOURCE_DEADLINE` -> `CONTRACT_SOURCE_CROSSOVER` | the index test, on `store.saved` |
| `source=source` -> `source=CONTRACT_SOURCE_CROSSOVER` in `_store.save` | the index test, on `store.saved` |
| delete the `logger.info("roll_gate.deadline ...")` call | nothing. **Declared survivor**: report it. It is an operator-facing log line, not a seam, and the arm it belongs to is pinned by three assertions above it. |

#### C3 (apply). The operator runbook - nothing below is run by the implementer

C3 is operator work, like A3. It is the step that makes the code in B and C live, removes the phase A
stopgap on ES and NQ, and hands those two contracts back to the gate. **Do it in this order.** Each
item exists because the one before it would otherwise land on a product in the wrong state.

**0. Preconditions.** B and C are committed, `PYTHONPATH=src python -m pytest tests -q` is green on
the whole suite, and `python -m ruff check --no-cache src scripts tests` is clean. Both belong to the
dispatching session, not to an implementer command.

**1. Deploy the image.** B and C are code, so they need a build. `.\scripts\deploy.ps1`, run bare
and never with `-Force` (the house form bypasses the dirty-tree gate). The script builds, migrates
from the freshly built image, then recreates; that ordering is the script's own and must not be taken
apart. Nothing in B or C adds a migration.

**2. Arm the gate on ES and NQ.** In `docker-compose.yml`, `ROLL_GATE_ENABLED: "false"` at `:138`
(ES) and `:239` (NQ) becomes `"true"`. GC's is already `"true"` at `:72`. This is a compose value, so
it takes effect on a container **recreate** and on nothing sooner.

**3. Remove the phase A pins, in the same edit.** Delete the two `RITHMIC_CONTRACT_OVERRIDE` lines
A2 added. This is not optional and it is not a later tidy-up: `run` returns None on
`provider.contract_override` before it does any work at all (`roll_gate.py:134-135`), so a product
that keeps its pin has an armed gate that can never fire. Arming the gate and keeping the pin is the
one combination that looks fixed and is not.

**4. Correct the persisted rows BEFORE the recreate.** W2 measured `public.active_contract` holding
`ES -> ESU6:CME` and `NQ -> NQU6:CME`. With the override gone, that row is tier 1b and it outranks
the calendar, so a recreate with the row untouched boots both products onto the dead contract again
and waits for the gate's startup run to move them. **Update, do not delete.** An update is reversible
by the same statement, and it does not depend on the tier cascade behaving as read.

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -c `
  "select root_symbol, instrument, source, confirmed_at from public.active_contract order by root_symbol;"
```

Record that output first; it is the rollback. Then:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -c `
  "update public.active_contract set instrument='ESZ6:CME', source='calendar_deadline', confirmed_at=now() where root_symbol='ES' and instrument='ESU6:CME';"
```

and the same for `NQ` / `NQZ6:CME` / `NQU6:CME`. The `and instrument=` clause is the safety: if
something has already moved the row, the update matches nothing and says `UPDATE 0` rather than
overwriting a newer answer.

**5. Recreate ES and NQ only.**

```powershell
docker compose --env-file .env.prod -p booksmart up -d --force-recreate --no-deps booksmart-es booksmart-nq
```

`--no-deps` for the same reason as in A3: without it compose may touch `timescaledb`, `nats` and
`rithmic-bridge`, which every other product is using.

**6. Verify, in this order.** The boot line first, because it is the one that says which contract is
actually being served, and B4 has by now added the served contract's own expiry to it:

```powershell
docker compose -p booksmart logs --tail 200 booksmart-es | Select-String "active_instrument|days_to_expiry|roll_gate"
```

Expect `ESZ6:CME`, a `days_to_expiry` near 91 rather than 0, and no `roll_gate.disabled`. Then the
row, with the same `select` as step 4. Then the tape, after 22:00Z on a trading day:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -c `
  "select instrument, count(*), max(timestamp) from public.minute_bars where timestamp > now() - interval '30 minutes' group by instrument order by instrument;"
```

`minute_bars` and `active_contract` are both in `public`, asked of `information_schema` on
2026-09-18 rather than assumed. The signal and options tables a diagnosis usually wants are in
`booksmart_data`, and these two are not; the schema is not derivable from the subject.

**7. One date to carry forward, and it is not this deploy's.** GC is still pinned, and W5 measured
that pin's fuse: `GCZ6`'s roll window opens **2026-10-23**. GC has no calendar deadline by design, so
the only thing that can move gold off `GCZ6` is the volume gate, and the volume gate cannot run while
the `GCZ6:COMEX` override stands. Removing GC's pin is a separate decision on a separate day with its
own runbook; what this plan asks is that the date is in the record rather than in somebody's head.
The `contract.days_to_expiry` CRITICAL that B6 ships is the backstop if it is not.

### Phase D - instrument the GC churn (DF4)

**D adds no fix. It adds the three instruments that would tell a fix from a guess**, and DF4 is
explicit that no speculative fix ships until one of them has measured something. Phase D is
independent of A, B and C in both directions: it touches no contract code and nothing in it has to
wait for them.

What is known and what is not, in one paragraph, because it decides every step below. W16 measured
**97 connects and 96 disconnects per product over the window, on all three products equally**
(97/96/96), peaking at 14 and 16 connects in the 13:00Z hour. W16 also measured that **96 of the 97
disconnects leave no server log line at all**, and that this is by construction rather than a bug:
`websockets` 14.2 exits `async for message in websocket` silently on a close with code 1000, 1001 or
none, and raises `ConnectionClosedError` only otherwise, so the `except` at `server.py:646-647` is
the only place that logs and it can only ever see the abnormal case. W17 measured the replay burst at
a median of **1,386 frames** per reconnect, max 1,437, 112,486 in total. W18 measured that the client
throws the `CloseEvent` away. So: the churn is real and symmetric across products, the server cannot
say why a socket closed, the client will not say either, and whether the replay burst stalls the main
thread is unmeasured. Those are the three holes, in order, and D1 to D6 fill them.

**The anti-goal is stated in the CONTRACT and restated here because it is the tempting move.** No
replay bound ships in this plan. Bounding the burst is the obvious fix and W17 is not evidence for
it: a burst that a browser absorbs in 40 ms is not a cause of anything, and the instrument that would
settle it is D5. A bound shipped now would be a change whose effect nobody could measure, on a path
that is the only reason a reconnecting client sees any history at all.

#### D1 (red). Every disconnect leaves a record, not one in ninety-seven

Create `tests/websocket/test_disconnect_record.py` with exactly this content:

```python
"""The disconnect record: one line per close, whatever the close code.

W16 of the fix plan: `websockets` 14.2 exits ``async for message in websocket``
SILENTLY on close code 1000, 1001 or none, and raises only otherwise. The
``except ConnectionClosed`` arm at ``server.py:646`` is therefore structurally
incapable of seeing the common case, and the measured window holds 97 connects
against 1 logged disconnect per product.

Driven through ``_log_disconnect`` rather than through ``_handler``, which
cannot be reached without faking the whole five-message handshake. The seam an
operator observes is the log RECORD, so that is what is asserted: its format
string, which is the greppable key, and its args, which are the facts. Not the
rendered sentence.
"""

from __future__ import annotations

import logging

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import WebSocketServer

ADDR = ("127.0.0.1", 51234)


class _ClosedWS:
    """Only the two attributes the record reads. Both are real properties on
    ``WebSocketCommonProtocol`` in websockets 14.2 and are set on every close."""

    def __init__(self, code: int | None, reason: str) -> None:
        self.close_code = code
        self.close_reason = reason


def _make_server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


@pytest.mark.parametrize(
    "code, reason",
    [
        (1000, ""),          # normal close: the browser navigated or reloaded
        (1001, "going away"),  # tab hidden / page unload
        (None, ""),          # connection lost with no close frame at all
        (1006, ""),          # abnormal: the one case that logs TODAY
    ],
)
def test_every_close_code_leaves_exactly_one_record(caplog, code, reason):
    """The first three are the 96. The fourth is the 1, and it must not double."""
    server = _make_server()

    with caplog.at_level(logging.INFO, logger="booksmart.websocket.server"):
        server._log_disconnect(_ClosedWS(code, reason), ADDR, 12.0)

    records = [r for r in caplog.records if r.msg.startswith("ws.client_disconnected")]
    assert len(records) == 1
    assert records[0].args == (ADDR, code, reason, 12.0)
```

Verify (RED):

```
PYTHONPATH=src python -m pytest tests/websocket/test_disconnect_record.py -q
```

Expected: 4 failed, `AttributeError: 'WebSocketServer' object has no attribute '_log_disconnect'`.
Commit this alone.

#### D2 (green). The record moves into the `finally`, where every close reaches it

FIND (exactly once at HEAD) in `src/booksmart/websocket/server.py`:

```python
        self._client_formats[websocket] = fmt
        logger.info(
            "WebSocket client connected: %s (format=%s)", client_addr, fmt
        )
```

REPLACE with:

```python
        self._client_formats[websocket] = fmt
        connected_at = time.monotonic()
        logger.info(
            "WebSocket client connected: %s (format=%s)", client_addr, fmt
        )
```

`time` is already imported (`server.py:14`).

FIND (exactly once at HEAD) in `src/booksmart/websocket/server.py`:

```python
        except websockets.exceptions.ConnectionClosed as e:
            logger.info("WebSocket client disconnected: %s (code=%s)", client_addr, e.code)
        except Exception:
            logger.exception("Error handling WebSocket client: %s", client_addr)
        finally:
            self._forget_client(websocket)
            drain_task = self._client_drain_tasks.pop(websocket, None)
            if drain_task is not None:
                drain_task.cancel()
                await asyncio.gather(drain_task, return_exceptions=True)
            logger.debug("Client removed from set: %s", client_addr)
```

REPLACE with:

```python
        except websockets.exceptions.ConnectionClosed:
            # Deliberately silent. The record is written unconditionally below,
            # because this arm can only ever see the abnormal close: 14.2 exits
            # the iterator without raising on 1000, 1001 and no code at all.
            pass
        except Exception:
            logger.exception("Error handling WebSocket client: %s", client_addr)
        finally:
            self._forget_client(websocket)
            drain_task = self._client_drain_tasks.pop(websocket, None)
            if drain_task is not None:
                drain_task.cancel()
                await asyncio.gather(drain_task, return_exceptions=True)
            self._log_disconnect(
                websocket, client_addr, time.monotonic() - connected_at
            )
```

The `logger.debug("Client removed from set: ...")` line is deleted rather than kept beside the new
one: it said less, at a level nothing runs at, about the same event.

FIND (exactly once at HEAD) in `src/booksmart/websocket/server.py`:

```python
    @staticmethod
    def _encode_binary(json_message: str) -> bytes:
```

REPLACE with:

```python
    def _log_disconnect(
        self, websocket, client_addr, held_seconds: float
    ) -> None:
        """One record per close, whatever the disposition.

        Args:
            websocket: The closed connection, read for its close code/reason.
            client_addr: The peer address, as logged at connect.
            held_seconds: How long the connection was held, from the caller's
                own monotonic reading, so this stays a small pure function.
        """
        logger.info(
            "ws.client_disconnected addr=%s code=%s reason=%s held_s=%.1f",
            client_addr,
            getattr(websocket, "close_code", None),
            getattr(websocket, "close_reason", ""),
            held_seconds,
        )

    @staticmethod
    def _encode_binary(json_message: str) -> bytes:
```

Verify:

```
PYTHONPATH=src python -m pytest tests/websocket/test_disconnect_record.py tests/websocket/test_ws_auth.py -q
python -m ruff check --no-cache src/booksmart/websocket/server.py
```

Expected: all pass, `All checks passed!`.

Mutations for D2:

| mutant | must fail |
|---|---|
| move the `_log_disconnect` call from the `finally` back under the `except ConnectionClosed` | nothing in this file, because the test drives the method directly. **Declared survivor, and it is the important one to report**: the placement is the whole fix and no unit test can see it, since reaching it needs the full handshake. It is verified instead by D8 step 4, which counts `ws.client_disconnected` lines against connects on the live tape. Say so in the report rather than claiming a kill. |
| `getattr(websocket, "close_code", None)` -> `1006` | `test_every_close_code_leaves_exactly_one_record`, three of four arms |
| `held_s=%.1f` -> `held_s=%d` | nothing: `record.args` carries the float either way and the assertion is on the args. **Declared survivor**, and it is the right trade - asserting the rendered string to kill it is what the house rule forbids. |
| delete the `pass` arm and restore the old `except ... as e: logger.info(...)` | nothing. Same declared survivor as the first row: it produces a duplicate line on the 1 abnormal close in 97, which only the live count in D8 can see. |

#### D3 (red). The close code survives the trip to the main thread

FIND (exactly once at HEAD) in `frontend/src/services/ws/protocol.ts`:

```ts
export type WorkerMessage =
  | { type: 'status'; status: WorkerConnectionStatus; protocol?: string }
```

REPLACE with:

```ts
export type WorkerMessage =
  | {
      type: 'status';
      status: WorkerConnectionStatus;
      protocol?: string;
      // Close code and reason, present only on 'disconnected'. The worker used
      // to discard the CloseEvent entirely, which is why a 97-reconnect window
      // could not say whether the server, the proxy or the tab caused any of it.
      code?: number;
      reason?: string;
    }
```

Append to `frontend/src/services/ws/protocol.test.ts` (any position; it has no ordering):

```ts
describe('disconnectedStatus', () => {
  it('carries the close code and reason across the worker boundary', () => {
    expect(disconnectedStatus({ code: 1006, reason: '', wasClean: false })).toEqual({
      type: 'status',
      status: 'disconnected',
      code: 1006,
      reason: '',
    });
  });

  it('keeps a clean 1000 distinguishable from an abnormal 1006', () => {
    // The two are the whole question the Monday window has to answer, and a
    // constructor that dropped either would still produce a valid message.
    expect(disconnectedStatus({ code: 1000, reason: 'bye', wasClean: true }).code).toBe(1000);
    expect(disconnectedStatus({ code: 1000, reason: 'bye', wasClean: true }).reason).toBe('bye');
  });
});
```

and add `disconnectedStatus` to that file's existing `import { ... } from './protocol';`.

FIND (exactly once at HEAD) in `frontend/src/services/ws/ConnectionManager.test.ts`:

```ts
    fake.drive({ type: 'status', status: 'disconnected' });
    expect(conn.getSnapshot().state).toBe('disconnected');
```

REPLACE with:

```ts
    fake.drive({ type: 'status', status: 'disconnected' });
    expect(conn.getSnapshot().state).toBe('disconnected');
    expect(conn.getSnapshot().lastError).toContain('1006');
```

and change that same test's earlier `disconnected` drive to carry the code:

FIND (exactly once at HEAD) in `frontend/src/services/ws/ConnectionManager.test.ts`:

```ts
    fake.drive({ type: 'status', status: 'connected' });
    expect(conn.getSnapshot().state).toBe('connected');

    fake.drive({ type: 'status', status: 'disconnected' });
```

REPLACE with:

```ts
    fake.drive({ type: 'status', status: 'connected' });
    expect(conn.getSnapshot().state).toBe('connected');

    fake.drive({ type: 'status', status: 'disconnected', code: 1006, reason: '' });
```

Verify (RED):

```
cd frontend && npx vitest run src/services/ws/protocol.test.ts src/services/ws/ConnectionManager.test.ts
```

Expected: 3 failed. The two `disconnectedStatus` cases fail on the missing export; the
ConnectionManager case fails on `expected null to contain '1006'`. Commit this alone.

#### D4 (green). One constructor, one call site, one log

FIND (exactly once after D3) in `frontend/src/services/ws/protocol.ts`:

```ts
/* -- worker → main messages ------------------------------------------------ */
```

REPLACE with:

```ts
/* -- worker → main messages ------------------------------------------------ */

/** The fields of a `CloseEvent` this codebase reads. Declared structurally so the
 *  constructor is callable from a test without a DOM event. */
export interface CloseEventLike {
  code: number;
  reason: string;
  wasClean: boolean;
}
```

FIND (exactly once at HEAD) in `frontend/src/services/ws/protocol.ts`:

```ts
export type WorkerCommand =
```

REPLACE with:

```ts
/** Build the disconnect message the worker posts. Lives here rather than in
 *  `worker.ts` for the reason that file's own header gives about
 *  `frameToWorkerMessage`: the handler cannot be reached from a test. */
export function disconnectedStatus(evt: CloseEventLike): WorkerMessage {
  return { type: 'status', status: 'disconnected', code: evt.code, reason: evt.reason };
}

export type WorkerCommand =
```

FIND (exactly once at HEAD) in `frontend/src/services/ws/worker.ts`:

```ts
    sock.onclose = () => {
      post({ type: 'status', status: 'disconnected' });
```

REPLACE with:

```ts
    sock.onclose = (evt: CloseEvent) => {
      post(disconnectedStatus(evt));
```

FIND (exactly once at HEAD) in `frontend/src/services/ws/worker.ts`:

```ts
import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  frameToWorkerMessage,
  type WorkerCommand,
  type WorkerMessage,
} from './protocol';
```

REPLACE with:

```ts
import {
  buildConnectionSubprotocols,
  buildRequestFrame,
  disconnectedStatus,
  frameToWorkerMessage,
  type WorkerCommand,
  type WorkerMessage,
} from './protocol';
```

FIND (exactly once at HEAD) in `frontend/src/services/ws/ConnectionManager.ts`:

```ts
        } else if (msg.status === 'disconnected') {
          // Reject in-flight RPCs; they will be re-driven after reconnect.
          this.rpc.rejectAllDisconnected();
          this.setState('disconnected');
        } else {
```

REPLACE with:

```ts
        } else if (msg.status === 'disconnected') {
          // Reject in-flight RPCs; they will be re-driven after reconnect.
          this.rpc.rejectAllDisconnected();
          const why = `close ${msg.code ?? 'none'}${msg.reason ? ` ${msg.reason}` : ''}`;
          console.warn('[ws] disconnected', { url: this.url, code: msg.code, reason: msg.reason });
          this.setState('disconnected', why);
        } else {
```

Verify:

```
cd frontend && npx vitest run src/services/ws
cd frontend && npx tsc -b
```

Expected: all pass, `tsc` silent. Never `npm run build` on this tree: `frontend/dist` is bind-mounted
into the running caddy container and served to the public edge on the next request.

Mutations for D4:

| mutant | must fail |
|---|---|
| `code: evt.code` -> `code: undefined` in `disconnectedStatus` | `carries the close code and reason across the worker boundary` |
| `reason: evt.reason` -> `reason: ''` | the same test, and `keeps a clean 1000 distinguishable` on the reason assertion |
| `this.setState('disconnected', why)` -> `this.setState('disconnected')` | the ConnectionManager state-machine test, on `lastError` |
| `msg.code ?? 'none'` -> `msg.code ?? 1006` | nothing, because no arm drives a codeless disconnect through the manager. **Declared survivor**: report it. It is a display default on a field the D8 window reads from the console object, not from the string. |

#### D5 (red). A main-thread stall, if there is one, has to be observable

Create `frontend/src/services/perf/longTasks.test.ts` with exactly this content:

```ts
import { afterEach, describe, expect, it, vi } from 'vitest';
import { LONG_TASK_MS, startLongTaskObserver } from './longTasks';

type Cb = (list: { getEntries: () => Array<{ duration: number; startTime: number }> }) => void;

/** Minimal stand-in for the global. Records what it was asked to observe and
 *  lets a test push entries through the callback the module registered. */
function stubObserver() {
  let cb: Cb = () => undefined;
  const observed: string[] = [];
  const disconnected = { count: 0 };
  class FakeObserver {
    constructor(callback: Cb) {
      cb = callback;
    }
    observe(opts: { type: string }) {
      observed.push(opts.type);
    }
    disconnect() {
      disconnected.count += 1;
    }
  }
  vi.stubGlobal('PerformanceObserver', FakeObserver);
  return { observed, disconnected, emit: (...d: number[]) => cb({ getEntries: () => d.map((duration) => ({ duration, startTime: 0 })) }) };
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('startLongTaskObserver', () => {
  it('reports a task over the threshold and ignores one under it', () => {
    const stub = stubObserver();
    const seen: number[] = [];

    startLongTaskObserver((duration) => seen.push(duration));
    stub.emit(LONG_TASK_MS - 1, LONG_TASK_MS + 1);

    expect(stub.observed).toEqual(['longtask']);
    expect(seen).toEqual([LONG_TASK_MS + 1]);
  });

  it('is a no-op where the entry type does not exist', () => {
    // Firefox and Safari ship no longtask. The observer CONSTRUCTOR succeeds
    // there and `observe` throws, which is the shape that would otherwise take
    // the whole app down at start-up on a browser nobody tested on.
    class ThrowingObserver {
      observe() {
        throw new TypeError('longtask is not a valid entry type');
      }
      disconnect() {}
    }
    vi.stubGlobal('PerformanceObserver', ThrowingObserver);

    expect(() => startLongTaskObserver()()).not.toThrow();
  });

  it('is a no-op where PerformanceObserver is absent entirely', () => {
    vi.stubGlobal('PerformanceObserver', undefined);

    expect(() => startLongTaskObserver()()).not.toThrow();
  });
});
```

Verify (RED):

```
cd frontend && npx vitest run src/services/perf/longTasks.test.ts
```

Expected: the suite fails to collect, `Failed to resolve import "./longTasks"`. Commit this alone.

#### D6 (green). The observer, and one line at the entry point

Create `frontend/src/services/perf/longTasks.ts` with exactly this content:

```ts
/**
 * Main-thread long-task observer.
 *
 * Exists to answer one question the 2026-09-18 freeze investigation could not:
 * whether the ~1,400-frame replay burst each reconnect delivers stalls the main
 * thread, or is absorbed. Nothing is fixed on the strength of a guess about it.
 *
 * Reporting is a callback rather than a fixed sink so the test drives it without
 * asserting on the console.
 */

/** 200 ms: over the 50 ms the longtask spec itself uses, because at 50 ms a busy
 *  chart reports constantly and the signal is lost in its own noise. */
export const LONG_TASK_MS = 200;

type LongTaskSink = (durationMs: number, startTimeMs: number) => void;

const defaultSink: LongTaskSink = (durationMs, startTimeMs) => {
  console.warn('[perf] long task', { durationMs: Math.round(durationMs), startTimeMs });
};

/** Start observing. Returns a disposer, which is a no-op where unsupported. */
export function startLongTaskObserver(sink: LongTaskSink = defaultSink): () => void {
  const Ctor = (globalThis as { PerformanceObserver?: typeof PerformanceObserver })
    .PerformanceObserver;
  if (!Ctor) return () => undefined;

  let observer: PerformanceObserver;
  try {
    observer = new Ctor((list) => {
      for (const entry of list.getEntries()) {
        if (entry.duration > LONG_TASK_MS) sink(entry.duration, entry.startTime);
      }
    });
    observer.observe({ type: 'longtask' } as PerformanceObserverInit);
  } catch {
    // Firefox and Safari have no longtask entry type. Not an error condition.
    return () => undefined;
  }
  return () => observer.disconnect();
}
```

FIND (exactly once at HEAD) in `frontend/src/main.tsx`:

```tsx
// Apply the persisted theme + UI scale before first paint (no flash of defaults).
applyStoredTheme();
applyStoredUiScale();
```

REPLACE with:

```tsx
// Apply the persisted theme + UI scale before first paint (no flash of defaults).
applyStoredTheme();
applyStoredUiScale();

// Never disposed on purpose: it lives as long as the document does.
startLongTaskObserver();
```

FIND (exactly once at HEAD) in `frontend/src/main.tsx`:

```tsx
import { applyStoredTheme } from './theme/theme';
```

REPLACE with:

```tsx
import { startLongTaskObserver } from './services/perf/longTasks';
import { applyStoredTheme } from './theme/theme';
```

Verify:

```
cd frontend && npx vitest run src/services/perf
cd frontend && npx tsc -b
```

Expected: 3 passed, `tsc` silent.

Mutations for D6:

| mutant | must fail |
|---|---|
| `entry.duration > LONG_TASK_MS` -> `>= LONG_TASK_MS` | nothing: the test emits `LONG_TASK_MS - 1` and `+ 1`, never the boundary. **Declared survivor, and it is accepted rather than fixed**: the threshold is a reporting choice with no behaviour downstream, so a boundary arm would pin a number the next measurement is expected to move. Contrast C2's `today < roll_start`, where the boundary decides a roll and the arm is mandatory. |
| `observer.observe({ type: 'longtask' })` -> `{ type: 'measure' }` | `reports a task over the threshold and ignores one under it`, on `stub.observed` |
| delete the `try/catch` around `observe` | `is a no-op where the entry type does not exist` |
| `if (!Ctor) return () => undefined;` deleted | `is a no-op where PerformanceObserver is absent entirely` |
| delete `startLongTaskObserver()` from `main.tsx` | nothing. **Declared survivor**: `main.tsx` is the composition root and has no test. It is one line, and D8 step 3 reads its output directly. |

#### D7 (instrument). The host sampler

Create `scripts/ws_churn_sampler.ps1`. **No red test, and the exemption is the house rule rather than
a shortcut**: it changes no product behaviour, it is a host script that no suite runs, and
`scripts/` holds several of these already. What it must not do is anything but read.

```powershell
<#
.SYNOPSIS
  Sample the host and the three product containers while the dashboard is open.

.DESCRIPTION
  The third instrument for the GC reconnect churn. D1-D6 say what the server and
  the browser saw; this says what the machine was doing underneath them, so a
  stall can be told from a starve. Appends one CSV row per interval and touches
  nothing. Run it from the repo root for the whole of a measurement window.

.EXAMPLE
  .\scripts\ws_churn_sampler.ps1 -Minutes 45 -OutFile D:\booksmart-data\ws-churn-2026-09-21.csv
#>
param(
  [int]$Minutes = 30,
  [int]$IntervalSeconds = 5,
  [string]$OutFile = "ws-churn-$(Get-Date -Format yyyyMMdd-HHmm).csv"
)

$deadline = (Get-Date).AddMinutes($Minutes)
$containers = @('booksmart-booksmart-1', 'booksmart-booksmart-es-1', 'booksmart-booksmart-nq-1')

if (-not (Test-Path $OutFile)) {
  'utc,cpu_pct,avail_mb,browser_cpu_s,container,cpu,mem' | Out-File -FilePath $OutFile -Encoding utf8
}

while ((Get-Date) -lt $deadline) {
  $utc = (Get-Date).ToUniversalTime().ToString('o')
  $cpu = (Get-Counter '\Processor(_Total)\% Processor Time' -ErrorAction SilentlyContinue).CounterSamples.CookedValue
  $mem = (Get-Counter '\Memory\Available MBytes' -ErrorAction SilentlyContinue).CounterSamples.CookedValue
  $browser = (Get-Process msedge, chrome -ErrorAction SilentlyContinue |
    Measure-Object -Property CPU -Sum).Sum
  $stats = docker stats --no-stream --format '{{.Name}},{{.CPUPerc}},{{.MemUsage}}' $containers
  foreach ($line in $stats) {
    "$utc,$([math]::Round($cpu,1)),$mem,$([math]::Round($browser,1)),$line" |
      Add-Content -Path $OutFile -Encoding utf8
  }
  Start-Sleep -Seconds $IntervalSeconds
}

Write-Output "wrote $OutFile"
```

Verify (this one is the dispatching session's, not the implementer's, because it runs for minutes):

```powershell
.\scripts\ws_churn_sampler.ps1 -Minutes 1 -IntervalSeconds 20 -OutFile "$env:TEMP\sampler-smoke.csv"
```

Expected: `wrote ...`, and the file holds a header plus three rows per interval. `docker stats
--no-stream` is a read. Nothing here restarts, recreates or writes to a container.

#### D8 (apply). The operator runbook for Monday 2026-09-21 13:30Z

**13:30Z is the US cash open and it is the hour the churn peaked in the measured window** (14 and 16
connects in the 13:00Z hour, W16). The window is worth 45 minutes, from 13:15Z to 14:00Z. Everything
below is read-only except the deploy in step 0.

**0. Before Monday.** D1 to D6 are code and need a build, so `.\scripts\deploy.ps1` (bare, never
`-Force`) has to have run. If it has not, steps 1 and 2 below still work and steps 3 and 4 return
nothing, which is a legitimate outcome to record rather than a reason to rush a deploy into the open.

**1. Start the host sampler first**, so it is already running when the window opens:

```powershell
.\scripts\ws_churn_sampler.ps1 -Minutes 45 -OutFile D:\booksmart-data\ws-churn-2026-09-21.csv
```

**2. Open the dashboard with DevTools on the Network tab, filtered to WS**, before 13:15Z. Leave it
open for the whole window and do not reload: a reload is itself a reconnect and it will be in the
count. What to record at the end: the number of WS rows, and for each one its close code from the
Frames tab. This is the direct reading and it needs no deploy.

**3. Take one Performance recording, 20 seconds, spanning a reconnect.** The reconnect is the event
to catch, so start the recording and then close the laptop lid or toggle the network off and on to
force one. What to record: total blocking time, the longest task in ms, and whether the long tasks
cluster at the reconnect or are spread through the recording. Cross-check against the console, which
after D6 prints `[perf] long task` with a duration for anything over 200 ms, and after D4 prints
`[ws] disconnected` with the close code.

**4. After the window, count the server side.**

```powershell
docker compose -p booksmart logs --since 45m booksmart |
  Select-String "ws.client_disconnected|WebSocket client connected" |
  Measure-Object |
  Select-Object -ExpandProperty Count
```

and then, for the disposition:

```powershell
docker compose -p booksmart logs --since 45m booksmart |
  Select-String "ws.client_disconnected" |
  ForEach-Object { ($_ -split 'code=')[1] -split ' ' | Select-Object -First 1 } |
  Group-Object |
  Select-Object Name, Count
```

**This is also the verification for D2's one declared survivor.** The mutant that matters - the
record sitting under the `except` rather than in the `finally` - is invisible to every unit test and
visible here in one number: connects and disconnects must now come out within one of each other,
against the 97-to-1 W16 measured. If they do not, D2 is wrong and no unit test would have said so.

**5. What each outcome means, decided now rather than in the moment.** Writing these down before the
measurement is the point: an instrument whose readings get interpreted afterwards will be read to
confirm whatever was already believed.

| reading | conclusion | what follows |
|---|---|---|
| close codes are mostly 1000/1001 | the client or the browser is closing deliberately - tab discard, sleep, a page-visibility path | the fix is client-side; the replay burst is a symptom, not a cause |
| close codes are mostly 1006 with no reason | the transport dropped: caddy, the tunnel, or the network | look at caddy first, `deploy/Caddyfile`; nothing in the Python server can cause it |
| a close code that is 1011 or 1012 | the server closed it, and that is a server bug | this becomes a diagnosis of its own, not a churn investigation |
| long tasks cluster at the reconnect, over ~1 s total | the replay burst IS an amplifier | a replay bound is then justified, measured, and gets its own plan |
| long tasks are spread out and small | the burst is absorbed | the replay bound stays unbuilt, and the anti-goal in the CONTRACT stands |
| host CPU is pinned or available memory is low across the window | the machine is starved and everything above is downstream of that | stop; this is an infrastructure question and none of the three instruments can answer it |

## Risks / escalation

### High-risk surfaces, named explicitly

**This plan touches the live emission path and production data. Two of its four phases are
production actions, and one is a write to a production table.** Stated here as a block rather than
scattered through the steps, because the steps are read one at a time and this is the part that has
to be read whole.

| surface | which step | why it is high risk | what bounds it |
|---|---|---|---|
| **The live contract every product subscribes to and emits on** | A3, C2, C4, C5 | This is the outage's own mechanism. A wrong contract here is not a degraded feature, it is three dark products, and the failure is silent: every process stays up, every health check passes, and the tape simply stops. | A3 is a compose value with a one-command rollback that loses nothing (no persisted write). C2 and C4 are pinned by 9 new tests and by 20-odd existing gate tests that must pass unchanged. C5 is ordered so the persisted row is corrected BEFORE the recreate reads it. |
| **A production `UPDATE` on `public.active_contract`** | C5 step 4 | A write to production data, on the table that decides which contract boots. | Two rows, scoped by `and instrument='ESU6:CME'` so a concurrent change makes it a no-op rather than an overwrite; the `select` that precedes it IS the rollback; and the same statement reverses it. It is not a delete and not a purge. **Take the `select` output before running the update, and paste it into the task file.** |
| **A production container recreate of two product services** | A3, C5 step 5 | A recreate reads `.env.prod` at container CREATE, so anything staged in that file since the last create fires in full and in a different session than the one that wrote it (D305, 35.1 hours of tape). | The D340 discriminator runs first in A3 and is measured passing as of 2026-09-18. **Re-run it, because both sides move.** `--no-deps` keeps the shared spine out of it. |
| **A new CRITICAL alert on a live pager** | B5, B6 | A CRITICAL routes to the `monitoring_critical` topic and is designed to wake somebody. A wrong threshold or a missing cooldown turns a real instrument into noise, and the way that ends is the topic being muted. | The rule carries its own 6-hour cooldown rather than the 600 s default, and the cooldown is pinned by its own test. GC is in scope on purpose and GC is healthy, so the first live reading is a known-good control. |
| **`frontend/dist`, which caddy serves to the public TLS edge per request** | D4, D6 | A bare `npm run build` in `frontend/` writes straight into the live mount with no image, no restart and no gate, and it silently breaks `deploy.ps1`'s rollback pairing. | Every frontend verification in this plan is `npx tsc -b` or `npx vitest run`, which touch nothing. **No step in this plan runs `npm run build`, and none may be "simplified" into doing so.** |

### What this plan does NOT touch, stated so it is checkable

- **No schema migration.** Nothing in A, B, C or D adds an `alembic/versions/` file. C2's new
  `source` value needs none: `ActiveContractModel.source` is `Column(Text, nullable=False)` with no
  enum and no check constraint (`src/booksmart/core/models.py:719`).
- **No `.env.prod` or `.env.staging` write, and no read of either.** The pins are compose
  `environment:` values, which is what makes them visible in `git diff` and reversible in one edit.
  If an implementer or an operator finds themselves reaching for `.env.prod`, the step has been
  misread.
- **Nothing under `config/` or `skills/`.** Both are live bind mounts and an edit to either is
  inside the running containers the instant the tool returns. This plan edits neither, so the
  ordering hazard that caused the 2026-08-14 incident does not arise. `scripts/ws_churn_sampler.ps1`
  is a NEW file in `scripts/`, which is not a mount; it is unrelated to
  `scripts/docker_autoheal.ps1`, which a Scheduled Task reads every five minutes and which nothing
  here goes near.
- **No `BaseFeed` or `BaseOptionsFeed` change, and no Rithmic path in Python.** All contract
  resolution stays in `ActiveInstrumentProvider` and `RollGate`, and all history still goes through
  the bridge.
- **No concurrency change.** D2 moves a log call into an existing `finally` that already runs on
  every path; it adds no task, no lock and no await.
- **No irreversible data operation.** No purge, no delete, no rewrite. The one write is the scoped
  `UPDATE` above.

### Hard-stop conditions for the implementer

Each of these ends the leg. Report and hand back; do not improvise around one.

1. **A FIND block does not match exactly once.** The plan states for every block whether it should
   score 1 at HEAD or 0-with-one-earlier-plan-block. Anything else means the tree has moved under
   the plan. Stop and report the block and the count. Do not search for "something similar".
2. **A test was already failing before the leg started.** Standing STOP condition. Run the file-scoped
   suite once before the first edit so this is distinguishable.
3. **A red step passes.** Three red steps in this plan contain arms that pass before the fix and are
   labelled as such (C1's gold case, C3's two control arms, and they are guards rather than
   requirements). Any OTHER red arm passing means the test is not testing what it says.
4. **A command runs longer than 30 seconds.** Cline kills at 30,000 ms and opencode at 120,000 ms.
   Every verification in this plan is file-scoped for that reason. The whole-suite
   `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
   belong to the dispatching session and must not be run from the leg.
5. **An edit would touch `.env.prod`, `config/`, `skills/`, `alembic/`, or run `npm run build`,
   `deploy.ps1`, `docker compose up`, `restart` or `exec`.** None of those is in any implementer
   step. If a step seems to need one, it has been misread.

### Escalation for the operator, and the two open questions

- **Phase A can be applied over the weekend and phase C cannot.** A is a compose value and a
  recreate; it is verifiable on the boot line and on history rows with the market shut. C ends in a
  deploy plus a database write and its verification wants live bars.
- **The first open question blocks nothing.** Whether HISTORY_PLANT still serves `ESU6` after expiry,
  and with what `rp_code`, cannot be probed from here: the plant allows one session per login and the
  bridge holds it. C4 is written to be correct either way - it triggers on `_daily_volume` returning
  None for an already-expired contract, whatever the reason - so the answer changes no code. It is
  recorded because it decides how urgent C is, not whether C is right.
- **The second open question is the whole of phase D.** Whether the replay burst stalls the browser
  main thread is unmeasured, and this plan deliberately ships no fix for it. If the Monday window
  returns "long tasks cluster at the reconnect", that is a new plan, not an amendment to this one.
- **GC's pin has a date and nothing in this plan removes it.** `GCZ6`'s roll window opens
  **2026-10-23**. GC is excluded from the calendar deadline by design (DP9), so the only thing that
  can move gold is the volume gate, and the volume gate cannot run while the pin stands
  (`roll_gate.py:134-135`). That decision is the operator's and it has a deadline.
- **A `Dnnn` is allocated at apply time, not now.** This leg allocated none. A3 needs one for the ES
  and NQ stopgap; C5 needs one for its removal. Grep `docs/work-inventory.md` for the highest
  `**Dnnn**`, take the next, and commit the append path-scoped immediately (D241). Two sessions share
  this working tree.
- **The CONTRACT block is undated on purpose.** It carries the literal `**FROZEN:** YYYY-MM-DD`. The
  operator dates it once the plan is settled and before the first implementation commit, after which
  `scripts/contract_freeze.py` refuses any edit to the block that is not a new `**AMENDED:** Dnnn`
  line in the same commit.

## Anchor check

Every FIND block above was counted against the file it names, at HEAD
`fcd7286c9f81c924f2bf6dfc73959e3f41256a22`, by `tasks/platform-freeze-find-count.py`.

Run it from the repo root before the first edit and again after each step, and read the count, not
the diff:

```
python tasks/platform-freeze-find-count.py
```

**A sibling instrument was written rather than reusing `tasks/options-fixes-a-find-count.py`**, for
two reasons, both mechanical.

1. That file's `PATH` pattern is `(?:src|tests|frontend)/[\w/.-]+\.(?:py|tsx|ts)`. It matches neither
   `docker-compose.yml` (phase A2) nor `scripts/ws_churn_sampler.ps1` (phase D7), so both of A2's
   blocks would resolve to whatever path happened to be mentioned earlier in the document, which is a
   silent wrong answer rather than an error.
2. That file requires a block scoring 0 at HEAD to appear in **exactly one** earlier plan block. This
   plan uses the append idiom - a REPLACE that re-states its own FIND and adds text after it - so a
   step editing text an earlier step inserted is contained by the inserting step's REPLACE **and** by
   its own, and the count is 2 by construction. The sibling requires **at least** one. That is the
   only behavioural difference between the two scripts, and it is documented in the new file's
   docstring. What the check exists to catch, a FIND that matches nothing anywhere, still scores 0
   and still fails.

Output, run 2026-09-18 from PowerShell:

```
step  plan_line  HEAD  target
A1          633     1  tests/test_compose_rollout_flags.py
A1          658     1  tests/test_compose_rollout_flags.py
A2          740     1  docker-compose.yml
A2          768     1  docker-compose.yml
B1          909     1  tests/test_contract_calendar.py
B1          924     1  tests/test_contract_calendar.py
B2          990     1  src/booksmart/core/contract_calendar.py
B3         1056     1  tests/test_active_instrument_routing.py
B4         1134     1  src/booksmart/core/active_instrument.py
B4         1162     1  src/booksmart/core/active_instrument.py
B4         1191     1  src/booksmart/main.py
B5         1248     1  tests/test_monitoring.py
B6         1361     1  src/booksmart/core/active_instrument.py
B6         1381     1  src/booksmart/core/active_instrument.py
B6         1404     1  src/booksmart/monitoring/service.py
B6         1459     1  src/booksmart/monitoring/service.py
B6         1479     1  src/booksmart/monitoring/service.py
B6         1496     1  src/booksmart/monitoring/service.py
C1         1579     1  tests/test_roll_gate.py
C2         1711     1  src/booksmart/core/contract_state.py
C2         1735     1  src/booksmart/core/contract_calendar.py
C2         1766     1  src/booksmart/core/contract_calendar.py
C2         1788     1  src/booksmart/core/roll_gate.py
C2         1803     1  src/booksmart/core/roll_gate.py
C2         1844     1  src/booksmart/core/roll_gate.py
C2         1858     1  src/booksmart/core/roll_gate.py
C2         1883     1  src/booksmart/core/roll_gate.py
C3         1954     0  tests/test_roll_gate.py  <== 2 earlier plan block(s) contain it
C4         2064     0  src/booksmart/core/roll_gate.py  <== 1 earlier plan block(s) contain it
C4         2086     0  src/booksmart/core/roll_gate.py  <== 2 earlier plan block(s) contain it
D2         2320     1  src/booksmart/websocket/server.py
D2         2341     1  src/booksmart/websocket/server.py
D2         2381     1  src/booksmart/websocket/server.py
D3         2434     1  frontend/src/services/ws/protocol.ts
D3         2481     1  frontend/src/services/ws/ConnectionManager.test.ts
D3         2498     1  frontend/src/services/ws/ConnectionManager.test.ts
D4         2527     1  frontend/src/services/ws/protocol.ts
D4         2547     1  frontend/src/services/ws/protocol.ts
D4         2566     1  frontend/src/services/ws/worker.ts
D4         2580     1  frontend/src/services/ws/worker.ts
D4         2605     1  frontend/src/services/ws/ConnectionManager.ts
D6         2772     1  frontend/src/main.tsx
D6         2791     1  frontend/src/main.tsx

rows=43
not_resolved=0
exit=0
```

**43 blocks, 40 scoring exactly 1 at HEAD and 3 scoring 0 by construction**, each of the three
contained in an earlier plan block as the step text states. `not_resolved=0`.

Three things the instrument does not do, stated so nobody reads more into a green run than is there.
It counts the FIND side only; a REPLACE is not checked against anything. It resolves a block's target
as the last repo-relative path mentioned at or before the FIND paragraph, so a step that mentions a
second file between its paragraph and its fence would be scored against the wrong one - no step here
does, and the printed `target` column is what proves it, which is why the table is pasted whole
rather than summarised. And the line numbers drift with any edit to the plan above them, so re-run it
rather than reading these numbers.
