# Platform freeze 2026-09-18 - fix plan (leg F2)

```
STATUS: complete (leg F6, the final plan-fix leg; no review round follows, D564)
APPLIED, corrected 2026-09-23 against production: CONTRACT deliverable 1 only, and not through
  this plan. `f2cdba07` (2026-09-21, D576) pinned `ESZ6:CME` and `NQZ6:CME` in
  `docker-compose.yml`, now at `:111` and `:172`, with a comment naming the removal trigger (the
  roll gate arming) but not an owner, and applied them by a targeted recreate of the two services
  rather than by the A3 runbook. `f2cdba07` is an ancestor of the deployed `7d3fe6ae`, and at
  2026-09-23T20:12:44Z the three product containers read `RITHMIC_CONTRACT_OVERRIDE` GCZ6:COMEX,
  ESZ6:CME and NQZ6:CME. NOT applied, each checked by grep with a positive control:
  deliverable 2 (`tests/test_compose_rollout_flags.py` holds 5 tests and no
  `RITHMIC_CONTRACT_OVERRIDE`); the DF7 row with the 2026-11-13 GC trigger (no `2026-11-13` in
  `docs/work-inventory.md`); phase B (`days_until_roll_for`,
  `roll_start` and `push_disagreement` have no match in `src/`, where `days_until_roll` does);
  phase C; and phase D (`scripts/ws_churn_sampler.ps1` does not exist). The CONTRACT stays
  undated, so nothing is frozen. The rest of this plan is the operator's to start.
LAST UPDATED: leg F6 has landed all nine round-2 rulings, the two kept "Anchor check" paragraphs
  and the `## Review round 2, disposition` table, in this order.
  (1) J5, the blocker: A3's final verification now reads row TIMING
  (`created_at - timestamp < interval '3 minutes'`) with GCZ6 in the instrument list as the
  concurrent control, and carries the measured healthy-GC output, the closed-market output, and the
  `source='live'` counter-example that makes the old form wrong; W11 gained the decay warning and
  its re-run; W13 gained the one line saying what its four counts measure; the Premises row split
  into five rows, one claim each; "Read this first" now says `13:29Z` with no source filter; the
  90-second history check no longer turns on the label. (2) J3: B5's import is a FIND/REPLACE pair,
  the instrument reads rows=43 not_resolved=0, and B5's red was re-proven in a scratch worktree with
  the pair applied -> `7 failed, 1 passed, 106 deselected in 7.38s`, the two DF8 arms failing on
  `KeyError: 'contract.push_disagreement'` and not on NameError. (3) J1: B6's verify is three
  commands, each timed three times, with the whole-file run moved to the dispatching session; the
  Steps preamble and the phase D `tsc -b` claim both corrected and now carry the 1.9x host-load
  spread. Then, in order: (4) J2, the Q3 disposition row, rewritten to say DF10 overruled it and
  naming the four things the plan actually ships, every one of them re-checked against the plan's
  own text by grep. (5) J6, the "Read this first" phase A row, which now names BOTH `Dnnn` rows and
  both trigger dates. (6) J7/DF11, CONTRACT deliverable 10, which takes the ruling's wording, plus a
  paragraph in the phase D preamble saying why `wasClean` cannot exist server-side (`websockets`
  14.2 re-checked here) and why frames sent is dropped rather than deferred. (7) J4, deliverable 13
  -> 12. (8) J8, the CONTRACT's six/seven file split, counted by the instrument itself. (9) J9, C3
  step 2 by service name with the measured before/after line table, plus the stale compose comment
  that A2 makes false, found while verifying it. Then (10) the two "Anchor check" paragraphs kept
  from the reviewer's beyond-the-brief work, the sequential applier (`applied_bad=0`, every block
  CRLF) and the gate scanner (`gate_problems=0`), each citing the round-2 report for the method
  because the instruments themselves were NOT rebuilt; and (11) the `## Review round 2, disposition`
  table at the end of the file, one row per J-finding with the command that shows it. "Read this
  first" was re-read last, and its one stale sentence (the `source` filter) had already gone with
  J5. Leg F4b's landed list, which this block replaces, is kept verbatim below this block.
TOOLS: leg F6 ran the D484 three-part probe at 2026-09-19. Bash ALIVE at probe time: unique file
  f6probe-9x4k2m.txt, content "probe-f6-9x4k2m-20260919" read back BY CONTENT, plus
  `git rev-parse HEAD` -> f4b3c1c3ed09e7054803fb7144fd39aa9207a689 (impossible-empty stdout).
  PowerShell ALIVE: unique file f6probe-ps-7q1v8z.txt read back by content, same HEAD, plus a
  line count of this file, then 3,911. Every psql read, container exec, timing run and gate run
  below went through PowerShell or a Python subprocess with encoding="utf-8".
  ⚠️ BASH LOST STDOUT LATER IN THE SAME LEG, after passing the probe: a `grep -niF "frames sent"`
  over this file returned EMPTY when the true answer was three hits, and the false zero was written
  into the J7 disposition cell before PowerShell refuted it the same minute. That is the third mode
  in AGENTS.md's blocked-probes entry, it is recorded in the note above the round-2 table, and it is
  why "Bash passed the probe" is not a licence to read an empty return as a zero anywhere in this
  plan. Worktrees: 12 at leg start, leg F6's own scratch worktree removed, 12 at leg end.
DECIDED: DP1 to DP16 below are locked. DF1 to DF11 in tasks/platform-freeze-2026-09-18.md are
  binding inputs and are not re-opened. The CONTRACT block is deliberately undated: the operator
  dates it before the first implementation commit. Review is CLOSED on this plan at two rounds
  (D564); from here a non-blocking finding is a docs/work-inventory.md row with a trigger.
OPEN: nothing in this plan. What is open is OUTSIDE it, and all of it is already written down
  below rather than being new here: Gate 0 must run against whichever tool is actually dispatched
  before any step (Q1); the OPEN blocker on whether the browser main thread stalls on the replay
  burst, which deliverable 12 measures and this plan deliberately does not bound; and the two
  `Dnnn` rows phase A allocates at apply time. This plan is not applied, except deliverable 1 by
  another route (see APPLIED, 2026-09-23). The operator decides.
```

**Leg F4b's status block, superseded by the one above.** It is kept verbatim rather than deleted,
because it is the only record of the ORDER in which round 1's fixes landed, and a dropped record
reads as work that was never done. Its `STATUS: complete` refers to leg F4b, not to this plan.

```
STATUS: complete (leg F4b, superseded)
LAST UPDATED: leg F4b has landed, in this order: (1) this block, replacing leg F4's; (2) A1's
  10-line comment block cut to 3 and its expected red corrected to the measured
  "2 failed, 17 passed, 2 skipped"; (3) A2's expected green corrected to "21 passed"; (4) C1's
  heading and its 19-line docstring cut to 14; (5) C1's SECOND find/replace pair, the H10 seed arm
  in tests/test_contract_state.py, with a two-command Verify and both measured reds; (6) C2's H10
  ternary in src/booksmart/core/contract_state.py, its Verify widened to three files with the
  measured "88 passed", and three new mutation rows; (7) a "Steps" preamble saying the counts are
  the check and the seconds are not; (8) Gate 0's file count corrected to 17 of 19 and a measured
  warning that a fresh worktree makes all 19 CRLF; (9) H14's integration file on B6's Verify, with
  its measured 12 passed / 6.3 s wall; (10) C3 step 7 rewritten for H5 and DF7; (11) H17's six
  `&&` replaced with Push-Location/Pop-Location, plus a measured phase D preamble showing the
  directory-wide vitest run is 64.2 s and breaks the 30 s kill, so every vitest line now names its
  files; (12) H15's summing count command replaced with a two-number Group-Object form; (13) the
  phase C preamble, which still promised GC the deleted C4 arm and now says one arm and names what
  covers gold instead; (14) the whole "Risks / escalation" section recounted onto A3/C2/C3, with
  the test bound measured exactly (8 new cases over 80 existing) and DF7's two-date wording;
  (15) the "Anchor check" re-run against this plan as it now stands, its 42-row table pasted whole
  with DF9's eol column, and the H4 plant-and-remove demonstration in which the shipped instrument
  answers not_resolved=1 on a planted later-fence FIND while the pre-H4 form answers 0; (16) W19,
  which answers review open question 4 by enumerating every ESU6/NQU6 consumer in src, config,
  skills and the non-test frontend, and names main.py:_on_instrument_change as the one fan-out;
  (17) the comment_budget note in the "Steps" preamble, naming the gate that refused two of this
  plan's own blocks; (18) two re-measurements into W2, taken once the docker engine came back up:
  public.active_contract is byte-identical a day on, and neither ES nor NQ carries a pin or an
  enabled gate, so the freeze this plan addresses is still live and phase A is still unapplied;
  (19) the "Review round 1, disposition" table at the END of this file, one row for each of H1 to
  H17 and each of the four open questions, naming where each was answered, plus the two defects
  this leg found that round 1 did not.
  All of C1 and C2 was re-proven in the scratch worktree from the plan's OWN find/replace text on
  2026-09-19: red "4 failed, 3 passed, 34 deselected" and "1 failed, 1 passed, 18 deselected",
  green "88 passed" and "All checks passed!", with comment_budget, test_hygiene and ruff all rc=0
  on the red commit. The instrument reads rows=42, not_resolved=0, exit 0.
  Leg F4b's first act was to spot-check leg F4's landed list, and the block it replaced UNDERSTATED
  that leg's work: phase C had already been rewritten to three steps (C1 red on ES/NQ index
  symbols, C2 green, the old C5 runbook renumbered to C3), the old C3/C4 pair is gone, and the
  instrument read rows=40 at that point rather than 43. Everything else leg F4 claimed is present
  where it said: the CONTRACT (14 deliverables, three new anti-goals, the 13-file check), "Read
  this first" (the phase C row, the landmine, the gold paragraph), Gate 0, B5's eight arms, B6's
  mutation table. One correction to that spot-check, made 2026-09-19 while writing the disposition
  table: the mutation table is 14 rows and not the 13 the earlier block said.
  "Read this first" has been read line by line against everything above and is true as written; the
  one claim in it with no evidence behind it, that public.active_contract was re-measured on
  2026-09-19, now has the query and its output in W2.
TOOLS: leg F4b ran the D484 three-part probe at 2026-09-19. PowerShell ALIVE: unique file
  psprobe-f4b-f4b-probe-8e29f303f7cd.txt, content "f4b-probe-8e29f303f7cd" read back, plus
  `git rev-parse HEAD` -> 4e7e30df9e26107e8d81b99437f7d1a112d5a047 and `git worktree list` (13
  entries). Bash ALIVE: unique file bashprobe-f4b-f4b-bash-52825500.txt read back by content, same
  HEAD, plus `wc -l AGENTS.md` -> 1054 (impossible-empty stdout). Every measurement below is taken
  from PowerShell or a local `python` under PYTHONPATH=src.
  Re-probed late in the leg, because neither answer holds for the life of a run: Bash
  `git rev-parse HEAD` -> 4db12dfb and `wc -l` on this file -> 3734, both impossible-empty, and
  PowerShell ran the anchor instrument, the psql read and the docker inspect with real output.
  Leg F4's probe, for the record: both shells alive at 2026-09-19 at HEAD 6a137f5e. Leg F2's:
  both alive 2026-09-18T21:1xZ at HEAD fcd7286c.
DECIDED: DP1 to DP16 below are locked. DF1 to DF10 in tasks/platform-freeze-2026-09-18.md are
  binding inputs and are not re-opened. The CONTRACT block is deliberately undated: the operator
  dates it before the first implementation commit.
OPEN: nothing this leg owns. What is genuinely undecided is the operator's, and it is listed under
  "Escalation for the operator": whether to recreate ES and NQ over the weekend, the five-day
  threshold and six-hour cooldown in B6, the order of the ES and NQ pin removal in C3, and the date
  on the CONTRACT block. Review open questions 1 to 3 stay open by design and the disposition table
  at the end of this file says why for each. The next action on this plan is review round 2, and
  under D564 that is the last round in which a non-blocking finding may become a plan edit.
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

10. The WebSocket server logs every disconnect once, with close code, reason and connection
    duration, from the `finally` arm so a clean close is recorded too.
11. The browser worker reports the close code, reason and `wasClean` instead of discarding them.
12. A `longtask` PerformanceObserver reports main-thread stalls.
13. `scripts/ws_churn_sampler.ps1` samples the host while the dashboard is open.
14. A Monday 2026-09-21 runbook for the operator.

**Checks that decide done.**

- This one, which is the dispatching session's and not the implementer's, because it runs past
  Cline's 30,000 ms ceiling. Thirteen files: the six the plan edits, and the seven that already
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
| **A** | Pins ES to `ESZ6:CME` and NQ to `NQZ6:CME` in `docker-compose.yml`, the same mechanism GC has run on since 2026-08-03. Adds a compose test. No source change. | A **targeted recreate of `booksmart-es` and `booksmart-nq` only**. A compose `environment:` value is read at container CREATE, so nothing happens until then, and a restart is not enough. | Decide whether to recreate over the weekend. Allocate **two** `Dnnn` rows at apply time, both written out in A3's Record section: (1) the ES and NQ stopgap pin, whose removal trigger is phase C or **2026-12-11**, whichever comes first, and whose removal hazard is retiring the `public.active_contract` row first; (2) the DF7 row saying gold has no durable roll and that B6's CRITICAL is its only backstop, trigger date **2026-11-13**. The second is the one a reader of this table alone would otherwise skip, and it is the gap that caused this outage, transplanted onto GC with a date on it. Nothing else. |
| **B** | Makes the served contract's expiry visible: in the boot line, as two metrics, as a CRITICAL page under five days, and as a WARNING when the bridge disagrees with what is confirmed. GC included. | A **rebuild and a full deploy**, because it is source. Nothing is live until then. | Approve the five-day threshold and the six-hour alert cooldown. Nothing else. |
| **C** | Gives ES and NQ a roll that does not need a human: the calendar sets a deadline the volume gate cannot miss. Then the ES and NQ pins come off. GC is not in phase C and its pin stays. | A rebuild and a full deploy, then a second, separate operator action to arm the gate and remove those two pins. | One decision: the order of the ES and NQ pin removal, which has a landmine, written out in C3. GC's exclusion is already decided and measured (DP9). |
| **D** | Measures the GC chart churn. Four instruments and a runbook. It fixes nothing on purpose. | Server and client instruments need a rebuild and a deploy; the sampler script and the runbook need neither. | Run the Monday runbook with the dashboard open, then read the numbers before anyone proposes a fix. |

**What is actually broken, in one paragraph.** ES and NQ were serving `ESU6` and `NQU6`, which
stopped trading at the third-Friday open on 2026-09-18, and neither has written a minute bar of any
kind since `13:29Z` that day, while GC kept writing to `20:59Z`. Both of those numbers are read off
`max(timestamp)` with no `source` filter, because `source` is the writer that last touched the row
and a heal rewrites it (W11, J5). Nothing could move them: the persisted `confirmed` contract
outranks the calendar, the roll gate is disabled on both, the bridge's front-month push has been
observability-only since D9, and no override was set. The calendar had been saying "roll" since
2026-09-11 and nobody asked it.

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

**Re-run 2026-09-19, byte-identical.** The same query returned the same two rows with the same
`confirmed_at` stamps, so nothing has moved them in the intervening day. Re-run it again before
acting on C3: this is a claim about *now*, and the whole of C3 turns on it.

**And the freeze itself is still live as of 2026-09-19**, which is the premise the whole plan stands
on, so it is measured rather than assumed:

```powershell
foreach ($c in @('booksmart-booksmart-es-1','booksmart-booksmart-nq-1','booksmart-booksmart-1')) {
  $e = (docker inspect $c | ConvertFrom-Json).Config.Env |
    Where-Object { $_ -like 'RITHMIC_CONTRACT_OVERRIDE*' -or $_ -like 'ROLL_GATE_ENABLED*' }
  "$c : $($e -join ' | ')" }

booksmart-booksmart-es-1 : ROLL_GATE_ENABLED=false
booksmart-booksmart-nq-1 : ROLL_GATE_ENABLED=false
booksmart-booksmart-1 : RITHMIC_CONTRACT_OVERRIDE=GCZ6:COMEX | ROLL_GATE_ENABLED=true
```

ES and NQ carry **neither** a pin nor an enabled gate, which is exactly the condition A1's first test
refuses, and GC carries both halves of the working mechanism. Nothing in phase A has been applied.
The filter is deliberate: the env list is dumped through `Where-Object` onto the two names needed,
per the secrets rule, and never printed whole.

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

⚠️ **The first reading DECAYS and the second does not. Added 2026-09-19 (J5).** `source` is which
writer last touched the row, and a nightly heal rewrites it, so the `max(timestamp)` of the `live`
group is not the age of the live tape. Re-running the identical query today:

```
ESU6 live 20827 | 2026-07-19 22:00 -> 2026-08-19 20:30
NQU6 live 18000 | 2026-07-19 22:00 -> 2026-09-07 06:29
GCZ6 live 10220 | 2026-08-03 05:22 -> 2026-08-13 18:26
```

ESU6 lost exactly 224 `live` rows and NQU6 exactly 221, which are W13's counts for the outage
morning below, so the heal relabelled the previous day's live rows to `history` inside one day.
**GC is the control that settles it**: GC is up and wrote bars to `2026-09-18 20:59`, the final
minute of Friday's session, and its newest `source='live'` row is 37 days old. The second reading,
that no `ESZ6`/`NQZ6` row of any source exists, is a count over an instrument name and is
unaffected; it was re-confirmed 2026-09-19. **Read the tape's age off row TIMING**
(`created_at - timestamp < interval '3 minutes'`, the `scripts/tape_coverage.py:36` form), never
off the label. A3's final verification uses that form.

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

**What these four counts measure, said once (J5, 2026-09-19).** They are rows grouped by
`created_at` WINDOW, and the `source` column here is only the name the group carried when the query
ran on 2026-09-18. They are a record of that morning's boot sequence: what wrote, and when. They
are **not** a health check and must not be re-used as one, because a heal has since relabelled the
224 and the 221 to `history` (W11). The window itself is unaffected, which is why these counts
stand where W11's `max(timestamp)` does not.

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

### W19. The consumers still keyed on ESU6/NQU6, enumerated (open question 4) (mechanism + measured)

Review round 1 settled `public.active_contract`, the tier cascade and the per-instrument table keys,
and left this: nobody had read the five consumers by name. They are read here, and the answer splits
into two halves that need different evidence.

**The literal-string half is measured and it is clean.** `ESU6|NQU6` over the whole tree, excluding
`tasks/`, returns 1,079 occurrences in 152 files, run 2026-09-19. Filtered to the paths that run in
production, there are exactly four `src/` files, two `config/` files, two non-test `frontend/src/`
files and **zero** under `skills/`:

| path | what the hit is | does a contract switch touch it |
|---|---|---|
| `src/booksmart/products/es.py:5,68` | docstring plus `reference_price=7675.0  # D317: ESU6 7674.00` | provenance only, and see below |
| `src/booksmart/products/nq.py:5,66` | the same pair, `29300.0  # D317: NQU6 29294.25` | as above |
| `src/booksmart/products/base.py:424-450` | docstring explaining why option roots are not the quarterly chain | no |
| `src/booksmart/core/database.py:33` | a pool-timeout calibration note citing an 8h aggregate over ESU6 trades | no |
| `config/templates/es-draft.yaml:122,141` | `price_regime` / `vol_regime` provenance, "re-measured on ESU6 tape" | see below |
| `config/templates/nq-draft.yaml:129,149` | the same two comments on NQU6 | see below |
| `frontend/src/features/chart/engine/profileBand.ts:31,288` | two calibration comments quoting per-contract percentages | no |
| `frontend/src/services/mock/fixtures/events.ts:59,71` | `contract: 'ESU6'` in the dev-mode mock fixture | no, it feeds no live path |

**No runtime lookup anywhere is keyed on the string `ESU6` or `NQU6`.** Every hit above is a comment,
a docstring, a calibration-provenance note or mock data.

**Two of them carry a NUMBER derived from the old contract, which the string filter cannot see, so
they are stated separately.** `reference_price` is the options spot fallback and the synthetic feed's
base (`products/base.py:663`, `feeds/simulator/synthetic_feed.py:34`, `main.py:3053-3055`); it is a
price LEVEL, and the quarterly roll spread moves the level by well under a per cent, so the fallback
stays fit for its purpose and this plan changes neither value. The `price_regime` and `vol_regime`
ladders are drift, trend and range statistics in index points rather than levels, so the same holds
for them. Both are named here so that a later calibration refresh knows its provenance line is one
contract stale; neither is in this plan's scope and neither blocks anything.

**The mechanism half is one function, and it answers all five consumers at once.**
`main.py:_on_instrument_change` (`src/booksmart/main.py:2700-2776`) is the single fan-out registered
at `:2778`, and it re-points each consumer by name, in this order: `_unseed_then_roll` for the order
book and feed, `heatmap.reset(new_sym)`, `level_reaction_monitor.reset`, `delta.reset`,
`episode_runner.reset`, `heatmap.set_historical_candidates([])` with
`historical_level_provider.repoint(new_sym)` for key levels, `bar_feed.on_instrument_change` for the
history feed, `svi.reset_session()`, then the volume profile, which snapshots the OLD symbol and
saves it before `reset_session(clear_developing=True)` and re-reads `get_latest(new_sym)` for the
prior day, then `absorption`, `flow_absorption` and `large_trades`, then
`monitoring.notify_indicator_reset("roll")`, and last, deliberately, `_broadcast_roll_hello` (D11:
the HELLO is what makes a connected client re-request its history, so everything else must have
re-pointed first). Options have their own listener at `:2890` and the recorder a third at
`recorder/capture.py:157`. The Rithmic options feed resolves its underlying through
`_resolve_underlying_contract` (`options/feeds/nats_options_feed.py:309-325`), which calls
`self._instrument_provider.get_symbol()` at call time; ES and NQ do not use that path at all, since
they are on the CBOE provider.

🔑 **And the part that matters for phase A: the pin does not go through that fan-out, because a
recreate restarts the process.** `commit_roll` returns `None` and fires no listener when
`old is None` (`active_instrument.py:464-473`), which is the boot seed's case. So on the recreate
every consumer above is constructed fresh against `ESZ6`, and there is no stale-state path to worry
about. The fan-out is what phase C's deadline roll uses, in a live process, and C2's tests are
written against `commit_roll`'s live branch for that reason.

**Conclusion, and it is the claim open question 4 asked to be checked: the cost is warm-up rather
than contamination.** W11 and W13 show every per-instrument table starts empty for the new contract;
this note shows every in-process consumer either restarts empty (phase A) or is explicitly re-pointed
and cleared (phase C), and that no code path carries the old symbol forward. The one thing still not
measured is unchanged from W13 and stated there as a risk rather than a premise: whether HISTORY_PLANT
serves ESZ6/NQZ6 back-month bars.

⚠️ **Correction, 2026-09-19: "no code path carries the old symbol forward" does NOT hold for the
signal tracker, which this inventory omits. D574.** `_active_signals` is keyed by signal and
carries each signal's own instrument label, and the feed loop passes `active_instrument`, which
`_on_instrument_change` sets only after it has already subscribed the new contract's subjects. So
inside a live roll a new-contract print is crossed against old-contract signals, which the calendar
spread alone can turn into a TARGET_HIT or STOP_HIT that never happened; afterwards those signals
fail the instrument check on every print and never get an outcome. It is unreachable until phase C
arms `ROLL_GATE_ENABLED`, which is why it is recorded here rather than fixed. **The trigger is
phase C, before the first live roll with any signal open**, and the fix is in D574's row
(`docs/work-inventory.md`); the full mechanism is `docs/tracker-intra-second-review.md`, X1.

## Premises

One claim per row, one label per row. Where a row's evidence is a working note, that note holds the
command and its output; the note is a transcript of a command run in this session, not a citation to
somebody's conclusion. Every command was run from PowerShell, on 2026-09-18 unless the row's `when`
column says 2026-09-19, which is the date the round-2 fixes were measured.

### The outage and phase A

| claim | label | evidence | when |
|---|---|---|---|
| ES and NQ have written no minute bar of ANY source since `2026-09-18T13:29Z` | measured | `select instrument, source, count(*), max(timestamp) ... where instrument in ('GCZ6','ESU6','NQU6') group by 1,2` -> `ESU6 history ... 2026-09-18 13:29:00+00`, `NQU6 history ... 13:29:00+00`, while `GCZ6 history ... 20:59:00+00`. Re-measured, unchanged | 2026-09-19 |
| The 224 ES and 221 NQ bars written that morning were written in real time, not backfilled | measured | W13, `created_at` window `06:42:00Z -> 13:30:00Z` | 2026-09-18 |
| `minute_bars.source` is rewritten after the fact, so it cannot date the live tape | measured | the identical W11 query one day apart: ESU6's `live` group fell 21051 -> 20827 (exactly W13's 224) and its `max(timestamp)` moved `2026-09-18 13:28` -> `2026-08-19 20:30`; NQU6 fell 18221 -> 18000 (exactly 221) | 2026-09-18 and 2026-09-19 |
| A healthy product returns a stale answer to a `source='live'` filter, so an empty one is not evidence of a failed restore | measured | GC wrote bars through `2026-09-18 20:59:00+00` and 118 of its last 119 bars are within 3 min of their own minute, yet its newest `source='live'` row is `2026-08-13 18:26` | 2026-09-19 |
| The rewrite is the nightly heal rather than the live writer | observed | held on the 3 instruments measured (ESU6, NQU6, GCZ6), each relabelled within one day; the scheduler entry was not found and is review open question 1 | 2026-09-19 |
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
   bound, which this plan deliberately does not contain. **Deliverable 12** is the measurement: the
   `longtask` PerformanceObserver, steps D5 and D6. (This read "Deliverable 13" until 2026-09-19,
   which was the number in the round-1 plan, where the deleted C4's deliverable sat ahead of phase D
   and shifted everything by one; 13 is the host sampler, D7. J4.)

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

⚠️ **That sentence was asserted rather than measured until 2026-09-19, and B6's verify broke it
(J1).** It is now measured per command, and the measurement carries a warning: the same command
timed on this host by two sessions one day apart differed by about **1.9x**, because one ran with
the market open and one on a closed Saturday. So a command near the limit is not safe merely because
one timing came in under it. The longest implementer command in this plan is `npx tsc -b` at
**20.7 s** (phase D preamble); the longest pytest command is C2's three-file line at **6.4 to 9.1 s**
here. Both leave enough headroom to survive that 1.9x. Anything that does not is split or moved.

**In every pasted "Expected" block the COUNTS are the check and the trailing seconds are not.** They
are real measured output, so they carry a wall time, and the same command re-run on this host moved
between 1.03 s and 2.71 s with nothing changed. A different number of seconds is not a discrepancy
to report; a different number of passes, failures, skips or deselects is.

⚠️ **`scripts/hooks/pre-commit` runs `scripts/comment_budget.py`, and it will refuse a commit whose
ADDED lines carry a docstring over 15 lines or a comment block over 3.** This is not a style note,
it is a step that fails: two REPLACE blocks in this plan were written past the cap and had to be cut
before their own red commit would go in. A1's block ran to 10 comment lines and C1's docstring to
19, and the gate answered `tests/test_roll_gate.py:821: this change adds 19 lines to a docstring,
cap 15` with a non-zero exit. Both are now inside the caps as written.

Three things about that gate that catch people out. **Only a line of CODE ends a comment block**, so
two comment paragraphs with a blank line between them are one block of both. It scores the **staged
index**, so `git add` first and then run it, which is what the hook does. And the reason the prose
in these blocks is short is the cap, not carelessness: where a REPLACE needs more explanation than
three lines, the explanation belongs in this plan and the code cites it. Do not "improve" a comment
in a REPLACE block by lengthening it, because the commit will then be refused and the implementer
will have no idea why.

One block in this plan is still over the cap and it is correct: C2's FIND fence in
`src/booksmart/core/contract_state.py` quotes a 5-line comment that exists at HEAD. A FIND is
DELETED text, and the gate scores added lines, so it does not score. Its REPLACE is 3 lines. If you
sweep this plan's fences with a cap checker, that one hit is the expected result and the only one.

### Gate 0. The CRLF probe, before the first implementation leg is dispatched (DF9)

**This is the dispatching session's job, not the implementer's, and no step below may start until
it passes.** `git config core.autocrlf` is `true` on this host, so git stores LF and checks out
CRLF, and **17 of the 19 files carrying a FIND block below are CRLF in the shared working tree**.
The two that are not are `src/booksmart/core/contract_state.py` and `src/booksmart/core/roll_gate.py`.
The instrument's `eol` column prints the answer for every FIND block, so the exposure is visible per
target, and re-running it is how you check these two numbers rather than trusting them.

⚠️ **Those two are LF in the SHARED tree only, and a fresh checkout makes all 19 CRLF.** Measured
2026-09-19: `contract_state.py` has 241 LF and **zero** CRLF in
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`, and in a `git worktree` created from the
same commit every one of its line endings is CRLF; `roll_gate.py` behaves identically.
`.gitattributes` pins `scripts/hooks/*` to `eol=lf` and nothing else, so neither file is LF by
declaration - something wrote them LF in place, and git has been storing LF and checking out CRLF
for them ever since. **So an implementer working in its own worktree, which is how both CLI routes
are dispatched, sees CRLF for every target in this plan**, and the two-file exception below does not
apply to it. Check the tree the leg will actually run in rather than this sentence.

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


# Contract resolution, after the 2026-09-18 ES/NQ freeze. What is pinned is the
# DISJUNCTION and never either arm: a pin is a stopgap and the gate is the
# durable answer, so which arm a product is on moves. Having neither is the bug.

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

Expected, measured in a scratch worktree on 2026-09-19 with this block applied from the text above
(H8 corrected the numbers that used to sit here, `2 failed, 1 skipped, 8 passed`, which were guessed;
these were run):

```
2 failed, 17 passed, 2 skipped in 2.65s
```

The two failures are what matters and the pass count moves with the file. They are
`test_every_product_can_move_its_own_contract[booksmart-es]` and `[booksmart-nq]`, each on the
message above. `[booksmart]` PASSES - that is the positive control, and a run where all three fail
means `_compose()` broke rather than the premise holding. **There are TWO skips, not one**: ES and NQ
both carry no pin at HEAD, so `test_a_declared_pin_names_this_products_own_contract` skips on both.
GC's case passes and proves the shape assertions are not vacuous.

The comment block above `PIN` is three lines because `scripts/comment_budget.py` refuses a fourth off
the pre-commit hook, and it scores ADDED lines, so every line of it counts. The outage narrative that
used to be there belongs to this plan, not to the file. Measured: this block staged and scored
returns `rc=0` from both `scripts/comment_budget.py` and `scripts/test_hygiene.py`.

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

Expected, measured in the same scratch worktree with A1 and A2 applied (H8: `11 passed` used to sit
here unhedged and was wrong by ten):

```
21 passed in 0.88s
All checks passed!
```

The pass count moves with the file; what matters is that **nothing fails and nothing skips**. No skip
remains because all three services now carry a pin, so the shape test runs on all three.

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

Expected: rows for both within two minutes, where today there are none at all (re-confirmed
2026-09-19: the same query over `ESZ6`/`NQZ6` returns `(0 rows)`). They will be labelled `history`,
which is the boot replay's own writer name; the check is that rows APPEAR, not what they are called,
because the label is rewritten later (W11). **If no rows ever appear it is not a failed recreate** -
it means HISTORY_PLANT does not serve the back month and the chart starts with no depth. The live
tape is unaffected and the detectors run off it, so it is not a rollback trigger.

Live bars cannot appear before the market opens. The market is closed until **2026-09-20 22:00Z**,
so a recreate run over the weekend is verified on the boot line and the history rows alone, and the
live row check is deferred to Sunday evening:

```powershell
# Sunday after 22:00Z, or Monday. `source` is WHICH WRITER LAST TOUCHED THE ROW and a nightly
# heal rewrites it, so this reads the write TIMING instead, the same discriminator
# scripts/tape_coverage.py:36 uses. GCZ6 is in the list as the CONCURRENT CONTROL, not as a
# subject: it is the product that is already healthy.
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, count(*) as rows, count(*) filter (where created_at - timestamp < interval '3 minutes') as written_live, max(timestamp) as last_bar from public.minute_bars where instrument in ('ESZ6','NQZ6','GCZ6') and timestamp > now() - interval '2 hours' group by 1 order by 1;"
```

**What a HEALTHY product returns for this query, so the operator can read the answer.** Every row
covering a minute the market was open, with `written_live` close to `rows` and `last_bar` within a
few minutes of now. Measured 2026-09-19 06:20Z against GC, which is up and was serving normally all
Friday, over the last two hours of Friday's session (`timestamp > '2026-09-18 19:00:00+00'`, the
same query with the window anchored on the last open session instead of on `now()`, because the
market is shut while this plan is being read):

```
 instrument | rows | written_live |        last_bar
------------+------+--------------+------------------------
 GCZ6       |  119 |          118 | 2026-09-18 20:59:00+00
(1 row)
```

119 bars, 118 of them written within three minutes of the minute they cover, last bar at the final
minute of the session. **ESU6 and NQU6 return no row at all for that window**, which is the dark
state phase A exists to end. That contrast is the check.

**And this is why the `source = 'live'` form the plan carried here until 2026-09-19 was wrong
(J5).** Run against the same healthy GC rows, the label says the opposite of the timing:

```
 instrument | source  | rows | written_live
------------+---------+------+--------------
 GCZ6       | history |  119 |          118
(1 row)
```

All 119 of GC's real-time Friday bars now read `source='history'`. GC's newest row labelled
`source='live'` is **2026-09-18 minus 37 days**, measured today:

```
 instrument | source  | count |        last_bar
------------+---------+-------+------------------------
 ESU6       | history | 97235 | 2026-09-18 13:29:00+00
 ESU6       | live    | 20827 | 2026-08-19 20:30:00+00
 GCZ6       | history | 36813 | 2026-09-18 20:59:00+00
 GCZ6       | live    | 10220 | 2026-08-13 18:26:00+00
 NQU6       | history | 98051 | 2026-09-18 13:29:00+00
 NQU6       | live    | 18000 | 2026-09-07 06:29:00+00
```

So a `source = 'live'` filter over `ESZ6`/`NQZ6` returns **nothing** after a heal has run, on a
restore that worked perfectly, and an empty result there is indistinguishable from "the recreate
failed and ES and NQ are still dark". The failure direction is a rollback of a correct fix on the
morning the operator needs to trade. This is the 2026-09-06 rule in `AGENTS.md`: the healthy case
produces exactly the observation that reads as a fault, so an absence is not a finding.

**The one way this check can still mislead, and its discriminator.** Run while the market is shut,
it returns zero rows for all three instruments, including healthy GC. Measured 2026-09-19 06:15Z,
a Saturday:

```
 instrument | rows | written_live | last_bar
------------+------+--------------+----------
(0 rows)
```

**GC's own row is the discriminator and costs nothing, because it is already in the query.** GC
present and ES/NQ absent means the restore failed. All three absent means the market is shut and
the check has not run yet; wait for the reopen at 2026-09-20 22:00Z and run it again. Do not read
the second case as a rollback trigger.

**Phase A also restores the ES and NQ OPTIONS page, and that is a second check (added 2026-09-19
by the orchestrating session, measured).** CBOE was never down. The CBOE chain is translated into
futures points off a fresh futures price, so when the futures tape died the options pipeline
stood down by design: the archived ES log carries `options.basis_stale: reason=futures_stale`
and `Options pipeline skipped (degraded): spot_source=stale`, 17 times on ES and 18 on NQ between
14:00Z and 20:00Z on 2026-09-18, and `booksmart_data.options_snapshots` holds its last ES row
in the 14:00Z hour and its last NQ row in the 13:00Z hour that day while GC wrote two an hour to
20:00Z. The Thursday control: ES wrote three an hour through the same afternoon. So after the
recreate, inside CBOE hours (ES near 24x5, NQ 13:15Z to 20:30Z), this must show ES and NQ rows
again; GC is in it as the concurrent control, and outside CBOE hours an ES or NQ absence is not a
finding:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select symbol, count(*) as snaps, max(fetched_at) as last_snap, string_agg(distinct spot_source, ',') as spot_source from booksmart_data.options_snapshots where fetched_at > now() - interval '2 hours' group by 1 order by 1;"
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

The arms above need `ActiveInstrumentProvider` in scope. `patch`, `datetime`, `timezone` and
`timedelta` are already imported at `tests/test_monitoring.py:8` and `:10`, so **nothing else is
missing** and no existing import line is rewritten. This is the second FIND/REPLACE pair of B5.

FIND (exactly once at HEAD) in `tests/test_monitoring.py`:

```python
import pytest
from fakes.monitoring_db import monitoring_db
from sqlalchemy.exc import PendingRollbackError

from booksmart.monitoring.registry import MetricPoint, MetricsRegistry
```

REPLACE with:

```python
import pytest
from fakes.monitoring_db import monitoring_db
from sqlalchemy.exc import PendingRollbackError

from booksmart.core.active_instrument import ActiveInstrumentProvider
from booksmart.monitoring.registry import MetricPoint, MetricsRegistry
```

**Why this is a FIND/REPLACE pair and not the prose instruction it was until 2026-09-19 (J3).**
Three instruments were blind to the prose form and all three said the step was fine without it.
The plan's own `tasks/platform-freeze-find-count.py` only counts a fence whose preceding paragraph
carries the token FIND, so the import was outside `rows` and outside the CONTRACT's "every FIND
block matches exactly once" check. The stated red count did not move either: without the import the
two DF8 arms fail on `NameError` instead of `KeyError` and the summary line still reads
`7 failed, 1 passed, 106 deselected`, so an implementer reading the summary first sees a match. It
then surfaced one commit later at B6 as `NameError: name 'ActiveInstrumentProvider' is not defined`
on exactly the two arms that pin DF8, which is the CONTRACT's own 13-file check failing at a green
step. As a pair it is mechanical, the instrument counts it, and `ruff` would catch a stray import.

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

Verify. **Three commands, not one, and the split is load-bearing (J1).**

```
PYTHONPATH=src python -m pytest tests/test_monitoring.py -q -k "contract or disagreement or expiry_page or days_out"
PYTHONPATH=src python -m pytest tests/test_active_instrument_routing.py tests/integration/test_monitoring_thresholds.py -q
python -m ruff check --no-cache src/booksmart/monitoring/service.py src/booksmart/core/active_instrument.py
```

Expected: `8 passed, 106 deselected`, then `43 passed`, then `All checks passed!`. The first line is
B5's own red command re-run green, so the eight arms B5 committed red are exactly the eight this
proves green. **The whole-file `tests/test_monitoring.py` run and the whole suite both belong to the
dispatching session**, and the whole-file run is already inside the CONTRACT's 13-file check, so
moving it there costs nothing.

**Why one command became three, measured.** Until 2026-09-19 this was a single three-file line, and
round 2 measured it at **30.9 s** on its first run, over Cline's 30,000 ms hard kill. Re-timed here
on 2026-09-19, three runs each, in a scratch worktree with the whole of B1 to B6 applied:

| command | run0 | run1 | run2 | result |
|---|---|---|---|---|
| the old single line, all three files | 17.0 s | 15.7 s | 16.0 s | `157 passed` |
| the same line, as round 2 measured it | 30.9 s | 29.9 s | 21.9 s | `157 passed` |
| **split 1**, `test_monitoring.py -k ...` | **5.5 s** | **5.4 s** | **5.4 s** | `8 passed, 106 deselected` |
| **split 2**, routing + integration thresholds | **4.5 s** | **5.3 s** | **4.9 s** | `43 passed` |
| the ruff line | 0.2 s | 0.2 s | 0.1 s | `All checks passed!` |
| `test_monitoring.py` whole file, now the gate's | 14.4 s | 12.9 s | 14.3 s | `114 passed` |

🔑 **The two measurement sets disagree by about 1.9x on the same command and the same host, and that
spread is the reason for the split rather than an argument against it.** Round 2 ran while the
market was open and this leg ran on a closed Saturday, so a single timing is not evidence that a
command is safe; a command whose measured range is 15.7 s to 30.9 s straddles a hard kill. The
splits are 5.5 s at their worst here, which stays inside 30 s even at twice the worst load
measured. What the implementer would otherwise see is `Command failed: Command timed out after
30000ms`, which says nothing about the code.

⚠️ **One more measured cost the implementer pays once: the FIRST pytest invocation in a fresh
worktree.** Split 1 took **16.2 s** as the first command run in this worktree and **5.4 s** warm,
same command, same files. One observation, cause not established, so treat it as the budget for the
first command of a leg and not as a property of any one command.

**`tests/integration/test_monitoring_thresholds.py` is in split 2 because B6 adds two rules to the
threshold set and that file is the only place the set is asserted as a whole (H14).** A rule added
with a typo'd key, or a duplicate `name`, passes every test in `tests/test_monitoring.py` and fails
there. It needs no running infrastructure despite its directory: measured 2026-09-19 at HEAD with
nothing up, `12 passed in 1.80s`, 6.3 s wall including interpreter start.

⚠️ **What the split gives up, stated so nobody has to rediscover it.** Split 1 runs 8 of
`tests/test_monitoring.py`'s 114 tests, so a B6 regression in the other 106 is invisible to the
implementer and is caught by the dispatching session's 13-file check instead. That is the trade the
30,000 ms kill forces. It is not a gap in coverage, only in WHO sees it and WHEN, and the
dispatching session runs that check before the work is accepted.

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

**One arm, and GC is deliberately outside it (DP9, DP15).** ES and NQ get a **calendar deadline**:
every month in `EQUITY_CONTRACT_MONTHS` is a month they actually trade, so reaching the served
contract's own roll window is sufficient evidence on its own. GC does not get one, because
`GC_CONTRACT_MONTHS` lists October and the GC tape has never carried an October contract (W13), so a
deadline would roll gold onto a month nobody trades.

⚠️ **This paragraph promised GC a second arm until 2026-09-19 and no such arm is built. Corrected
rather than deleted, because a reader who saw the old wording will look for it.** The round-1 plan's
C4 gave GC "tolerance of a deleted contract" in the volume path, covering W7's deadlock where the
confirmed leg's history fetch comes back `error` and `run` stands down before it ever asks about the
candidate. **DF6 deleted C4 with its deliverable, so phase C ships the deadline arm and nothing
else.** The reason is that C4's branch is unreachable on every product, which the Premises table
records with its mechanism: on ES and NQ the deadline arm returns before the fetch, and on GC `run`
returns at `roll_gate.py:134-135` on `provider.contract_override`, and GC is pinned in every phase
of this plan.

**So what covers gold, stated plainly because "GC gets nothing here" is the kind of sentence that
reads as an omission.** Three things, none of them in phase C. GC is pinned to `GCZ6:COMEX` and a
pin is exact. B6 ships a `contract.days_to_expiry` CRITICAL that pages on all three products,
including GC, from about 2026-11-20. And DF7 rules that GC's pin is **re-cut to the next liquid
month** when that alert pages, rather than removed; C3 step 7 carries the dates and the reason.
A durable GC roll needs a liquid-month list and measured crossover timing, and it is an explicit
anti-goal of this plan.

The deadline arm also skips the fetch entirely, so on ES and NQ it walks around W7 rather than
through it. That is a property, not a coincidence: the one product whose contract the plant is most
likely to have deleted is the one that has been stranded on it.

**Declared limitation, stated here rather than discovered later.** The deadline rolls to
`get_next_contract(served)`, one contract per run, not to the calendar's front month. A product
three contracts stale therefore takes three runs (startup, then 21:15 UTC daily) to catch up. That
is deliberate: the alternative jumps an arbitrary distance on one calendar read, and the boot seed
already owns the cold-start case. Today's actual gap is one contract, so this costs nothing now.

#### C1 (red). A contract past its own roll window rolls with no volume evidence, and the seed keeps that roll's stamp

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

    ES and NQ sat on ESU6/NQU6 while the calendar had said roll since 09-11 and
    nothing asked the calendar. ``fetcher.calls == []`` is what pins the arm: the
    fetcher answers ``error`` on every symbol, which is W7 on an index product, so
    the roll is reachable only by NOT asking, and a gate that rolled off volume
    would satisfy an assertion on the outcome alone.

    Both dates kill different mutants. 09-11 IS the roll start, so it is the only
    date that separates ``today < roll_start`` from ``today <= roll_start``. 09-21
    is past expiry, where the calendar's own front month has already moved to Z6,
    so it is the only date that separates an anchor on the SERVED contract from an
    anchor on the front month - the confusion that shipped the "84 days" field.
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

**Second file, and it is the seed half of this step's heading (H10).** C2 adds a second source that
means "the contract moved", and the boot seed hands `confirmed_at` through for one source only. A
deadline roll that nothing carries forward loses D13's marker on the first process start after it,
which is the one morning the marker is worth having. FIND (exactly once at HEAD) in
`tests/test_contract_state.py`:

```python
async def test_seed_carries_the_stamp_of_a_persisted_crossover(store):
    """D13's marker on a cold load.

    The roll happens on a 21:15 UTC cron with nobody watching, and the process
    that serves the chart the next morning has rolled nothing itself, so the
    only place its epoch can come from is the row.
    """
    await store.save("GC", "GCZ6:COMEX", source=CONTRACT_SOURCE_CROSSOVER)
    row = await store.load("GC")
    assert row is not None

    provider = _provider()
    await seed_active_contract(provider, store=store, bars=None)

    assert provider.confirmed_at == row.confirmed_at
```

REPLACE with (the original test, unchanged, then the new arm appended after it):

```python
async def test_seed_carries_the_stamp_of_a_persisted_crossover(store):
    """D13's marker on a cold load.

    The roll happens on a 21:15 UTC cron with nobody watching, and the process
    that serves the chart the next morning has rolled nothing itself, so the
    only place its epoch can come from is the row.
    """
    await store.save("GC", "GCZ6:COMEX", source=CONTRACT_SOURCE_CROSSOVER)
    row = await store.load("GC")
    assert row is not None

    provider = _provider()
    await seed_active_contract(provider, store=store, bars=None)

    assert provider.confirmed_at == row.confirmed_at


async def test_seed_carries_the_stamp_of_a_persisted_deadline_roll(store):
    """The same marker, for the roll C2 makes normal on ES and NQ.

    The source string is written literally rather than imported, because this
    arm is committed one step before ``CONTRACT_SOURCE_DEADLINE`` exists and an
    import of a missing name fails COLLECTION, which takes every other test in
    this file down with it and hides what the red run is about.
    """
    await store.save("ES", "ESZ6:CME", source="calendar_deadline")
    row = await store.load("ES")
    assert row is not None

    provider = ActiveInstrumentProvider(root_symbol="ES")
    await seed_active_contract(provider, store=store, bars=None)

    assert provider.confirmed_at == row.confirmed_at
```

`ActiveInstrumentProvider` is already imported in this file (`tests/test_contract_state.py:50`), so
no import edit. The arm constructs its own provider rather than calling the module's `_provider()`
helper, because that helper is hardcoded to `root_symbol="GC"` (`:119-120`) and this arm is about a
product that has a calendar deadline.

Verify (this is the RED step, so both commands must FAIL). **B2 has to be in before the first one
runs**, because `roll_start` is the primitive B2 extracts; without it every arm errors on
`AttributeError: 'EquityIndexContractCalendar' object has no attribute 'roll_start'` and the run
says nothing about the deadline. The second command does not depend on B2.

```
PYTHONPATH=src python -m pytest tests/test_roll_gate.py -q -k "deadline or roll_window or unusable_fetch"
PYTHONPATH=src python -m pytest tests/test_contract_state.py -q -k "stamp"
```

Expected, measured in a scratch worktree on 2026-09-19 at `6a137f5e` with B2 and both blocks applied
from the text above:

```
4 failed, 3 passed, 34 deselected in 1.03s
1 failed, 1 passed, 18 deselected in 2.02s
```

The four failures are the four parametrisations of
`test_an_index_contract_inside_its_own_roll_window_rolls_with_no_volume`, each on
`assert None == 'ESZ6:CME'` or `assert None == 'NQZ6:CME'`, with
`roll_gate.fetch_unusable symbol=ESU6 status=error` in the captured log above the assertion. That
log line is W7 happening in the red run: the gate asks the plant about a month it has dropped, gets
`error`, and stands down, which is exactly the state ES and NQ were in.

The **three passes in the first command are expected and are guards rather than requirements**, so
say so in the commit message. `test_an_unusable_fetch_on_a_live_index_contract_still_stands_down`
(two arms) and `test_gold_does_not_roll_on_a_calendar_deadline` all pass before the fix, because a
gate with no deadline arm at all trivially satisfies "did not roll". They are committed red
alongside the others because they are the arms that stop C2 from over-applying, and a guard written
after the fix is a guard written to agree with it.

The second command's one failure is `test_seed_carries_the_stamp_of_a_persisted_deadline_roll`, on
`assert None == datetime.datetime(2026, 9, 19, 4, 58, 5, 690101)` - the timestamp is whatever the
store wrote, so the implementer's own run will show a different one and that is not a discrepancy.
`None` is the seed dropping the epoch because the row's source is not the crossover. Its one pass is
`test_seed_carries_the_stamp_of_a_persisted_crossover`, unchanged and still green, which is the
control: the same assertion on the source the seed already carries.

Commit both files together, as one red commit. They are one behaviour - a roll the calendar
authorised - split across the gate that performs it and the seed that reads it back.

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

The seed has to learn the new source in the same step that creates it, or the first process start
after a deadline roll drops D13's marker (H10). FIND (exactly once at HEAD) in
`src/booksmart/core/contract_state.py`:

```python
        # The row's stamp is a roll epoch only when a crossover wrote it. Every
        # other source is boot deciding where to START, and their confirmed_at
        # is the moment the seed ran, so passing it on would put D13's marker on
        # a fresh deploy at a time nothing happened -- a line the trader cannot
        # tell from a real roll.
        provider.prime_initial_instrument(
            instrument,
            confirmed_at=(
                row.confirmed_at if row.source == CONTRACT_SOURCE_CROSSOVER else None
            ),
        )
```

REPLACE with:

```python
        # Both gate sources mean the contract MOVED, so the stamp is a roll
        # epoch. Every other source is boot deciding where to start, and its
        # stamp is when the seed ran: D13's marker on a fresh deploy.
        provider.prime_initial_instrument(
            instrument,
            confirmed_at=(
                row.confirmed_at
                if row.source in (CONTRACT_SOURCE_CROSSOVER, CONTRACT_SOURCE_DEADLINE)
                else None
            ),
        )
```

The comment shrinks from five lines to three because `scripts/comment_budget.py` caps a comment
block at three ADDED lines and this hunk rewrites the whole block, so all five count as added. The
`--` that the old text used is a prose double hyphen, which `.vale.ini` bans anyway.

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
PYTHONPATH=src python -m pytest tests/test_roll_gate.py tests/test_contract_calendar.py tests/test_contract_state.py -q
python -m ruff check --no-cache src/booksmart/core/roll_gate.py src/booksmart/core/contract_calendar.py src/booksmart/core/contract_state.py
```

Expected, measured in the same scratch worktree on 2026-09-19 with B2, C1 and C2 applied:

```
88 passed in 1.64s
All checks passed!
```

That is C1's five failures turned green and every pre-existing test in all three files still
passing, which is the behaviour-preservation proof for the restructure: each of the older gate tests
runs a product whose served contract is outside its own roll window, so all of them still take the
`else` branch, and every older seed test uses a source that is in neither arm of the widened tuple.
It is also the measurement that closes W7 for ES and NQ: C1's fetcher answers `error` on every
symbol, so a roll is only reachable by not fetching at all.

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
| the seed's `row.source in (CROSSOVER, DEADLINE)` -> `row.source == CONTRACT_SOURCE_CROSSOVER` | `test_seed_carries_the_stamp_of_a_persisted_deadline_roll` |
| the same tuple -> `row.source == CONTRACT_SOURCE_DEADLINE` | `test_seed_carries_the_stamp_of_a_persisted_crossover`. This is the arm that stops the widening from being a swap, and it is why the crossover test is named in C1's red output as the control rather than treated as background. |
| the same ternary -> `confirmed_at=row.confirmed_at` unconditionally | `test_a_seeded_first_observation_is_not_a_roll`, which is pre-existing and covers `recorded` and `resolved`. Run it to confirm the widening did not make the ternary vacuous. |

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

**2. Arm the gate on ES and NQ.** In `docker-compose.yml`, `ROLL_GATE_ENABLED: "false"` becomes
`"true"` in the **`booksmart-es`** service block and in **`booksmart-nq`**. GC's is already `"true"`
in `booksmart-gc`. This is a compose value, so it takes effect on a container **recreate** and on
nothing sooner.

⚠️ **Find those two by service name, not by line number, and the reason is this step's own
ordering.** Both numbers MOVE when phase A lands, because A2 inserts ten lines into the ES block and
eight into NQ's, and C3 runs after phase A. Measured 2026-09-19, the same file before and after A2
is applied:

| flag | before phase A | after phase A |
|---|---|---|
| GC (`booksmart-gc`) | `:72` | `:72` |
| ES (`booksmart-es`) | `:138` | **`:148`** |
| NQ (`booksmart-nq`) | `:239` | **`:257`** |

This step used to give `:138` and `:239` bare (J9). At `:138` after phase A you land on a comment
line inside the pin block A2 added; at `:239` you land well short of NQ's flag.

⚠️ **And the comment directly above each of those two flags is FALSE for the whole window between
phase A and this step.** At HEAD it reads "This product carries no `RITHMIC_CONTRACT_OVERRIDE`, so
arming it here is what lets the gate move the contract it trades", and A2 gives the product exactly
that override, 34 lines above on ES and 78 above on NQ. Measured in the worktree with A2 applied:
`RITHMIC_CONTRACT_OVERRIDE: "ESZ6:CME"` at `:114` against the claim at `:146`, and `"NQZ6:CME"` at
`:179` against `:255`. A2 does not touch that comment and should not, because rewriting it would add
an anchor for no gain while the pin is the thing that makes it wrong. **Step 3 below is what makes
it true again**, so correct the two comment blocks in the same edit that deletes the pins. Until
then, a reader who trusts that sentence arms the gate and stops, which is precisely the combination
step 3 exists to prevent.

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

**7. Two dates to carry forward, and neither is this deploy's. GC's pin stays on. Nothing in this
step is an instruction to remove it (DF7).**

The dates, all three measured on 2026-09-19 against the repo calendar through
`ActiveInstrumentProvider(root_symbol="GC").calendar`, the last one with B2 applied:

| what | date |
|---|---|
| the repo calendar's roll window for `GCZ6` opens (`roll_start`) | **2026-10-23** |
| the repo calendar's front month flips `GCZ6` -> `GCG7` | **2026-10-30** |
| the repo's `first_notice_date` for `GCZ6` | 2026-10-30 |
| the repo's `expiry_date` for `GCZ6` | 2026-11-25 |

W5 records the exchange's own dates beside these, first notice **2026-11-30** and last trade
2026-12-29, and the gap is the point: **the repo calendar is deliberately about five weeks early**,
because a long gold future has to be out before first notice or it is deliverable. Do not read the
repo's `first_notice_date` as the exchange's.

⚠️ **The sentence that used to sit here said the only thing that can move gold off `GCZ6` is the
volume gate. That is wrong and it is wrong in the dangerous direction (H5), so it is corrected
rather than deleted.** The boot seed can move gold too, and from 2026-10-30 it will. The mechanism,
read at `src/booksmart/core/contract_state.py:196-239` on 2026-09-19:

1. The pin short-circuits `seed_active_contract` at `:196`, which returns before reading the store.
   That is the only reason the question does not arise today.
2. Remove the pin and the seed reaches `store.load("GC")` at `:205`, which returns **None**: W2
   measured `public.active_contract` holding rows for ES and NQ and **no row for GC at all**, run
   2026-09-18. Tier 1b therefore does not answer either.
3. The seed falls to `recorded_max_volume_contract` off the bars (`:227-230`) and, when that returns
   None, to `resolve_active_instrument_async()` (`:232`), whose last tier is
   `self._calendar.get_front_month(as_of)` (`active_instrument.py:550`). On or after **2026-10-30**
   that tier answers **`GCG7`**.
4. Whatever it picks, `:239` **writes the row**. So a wrong answer is persisted at tier 1b on the
   spot, which is the W2 landmine created fresh rather than inherited.

So removing GC's pin is not "handing gold back to the gate". Before 2026-10-30 it hands gold to the
recorded-volume path, and on or after 2026-10-30 a quiet bar table hands it to the calendar, which
says `GCG7`. **Any future runbook that removes GC's pin writes a `public.active_contract` row for GC
first, naming the contract that should actually be served, using the same `update`-shaped statement
as step 4 above.** That row is what makes the removal decide the outcome instead of discovering it.

That runbook is a separate decision on a separate day and this plan does not schedule it. What this
plan asks is that the two dates are in the record rather than in somebody's head. The
`contract.days_to_expiry` CRITICAL that B6 ships is the backstop if they are not, and W5 measured
that it pages from about 2026-11-20.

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

**Two fields left the server-side deliverable on 2026-09-19, ruling DF11, and neither is deferred.**
Deliverable 10 used to read "close code, reason, `wasClean`, connection duration, and frames sent"
and D2 ships three of those five (J7).

- **`wasClean` is a browser concept and cannot exist on the server.** It is `CloseEvent.wasClean`,
  which is deliverable **11**'s subject, is in `protocol.ts`, and is asserted by D3's vitest arms.
  Measured 2026-09-19: `websockets` is 14.2 and `'wasClean' in dir(WebSocketCommonProtocol)` is
  `False`. An implementer taking the old deliverable literally would have invented one.
- **Frames sent is real, and it is dropped rather than deferred**, because DF4's question is why the
  socket drops and the replay size per reconnect is already known from the logs: W17 measures a
  median of 1,386 frames, max 1,437, 112,486 over 97 reconnects. A second counter would re-derive a
  number this plan already has. If it is ever wanted it is a new deliverable with its own step, and
  that step has to read the counter **before** `_forget_client`, because D2 calls `_log_disconnect`
  after it in the `finally` and the per-client state is already gone by then.

**How every frontend command below is written, and why it is not the obvious form (H17).** Windows
PowerShell 5.1 has no `&&`; it is a parser error, not a warning, so `cd frontend && npx vitest run`
fails before it starts anything. Each verify line is therefore one self-contained PowerShell
statement using `Push-Location`/`Pop-Location`, which also means a line does not depend on the line
before it having moved the working directory - both CLI implementer routes may or may not keep shell
state between commands and neither documents which.

⚠️ **And the obvious wide form breaks the 30 s budget, which is a hard kill rather than a slow
test.** Measured 2026-09-19 from `frontend/`:

| command | wall |
|---|---|
| `npx vitest run src/services/ws` (the whole directory, 8 test files) | **64.2 s** |
| `npx vitest run src/services/ws/protocol.test.ts src/services/ws/ConnectionManager.test.ts` | 6.0 s |
| `npx vitest run src/services/ws/ConnectionManager.test.ts` | 5.9 s |
| `npx tsc -b` | 20.7 s, rc 0 |

Cline kills any command its `run_commands` tool starts at 30,000 ms and no flag raises it, so the
directory-wide run comes back as `Command failed: Command timed out after 30000ms` and says nothing
about the code. **Every vitest line below therefore names its test files.** The cost is almost
entirely jsdom environment setup per file, not the tests, which is why two files cost 6 s and eight
cost 64 s. `npx tsc -b` at 20.7 s is the longest implementer command in this plan and it is inside
budget by 9 s; if it ever stops being, it moves to the dispatching session like the whole-suite run.

⚠️ **That sentence was FALSE until 2026-09-19 and J1 is what made it true.** B6's verify was a
single three-file pytest line measured at **30.9 s**, longer than `tsc -b` and over the kill. It is
now split into two commands of 5.5 s and 5.3 s at their worst, with the whole-file
`tests/test_monitoring.py` run moved to the dispatching session; the timings are in B6. The longest
pytest command that reaches the implementer is now C2's, at 6.4 to 9.1 s over three runs. Read
`tsc -b`'s 9 s of headroom against the **1.9x** spread two sessions measured on this host for the
same command one day apart: 20.7 s at that factor is 39 s, so `tsc -b` is the one implementer
command in this plan that could still be killed on a loaded host. If it is, it moves; it does not
get retried.
Never `npm run build` on this tree: `frontend/dist` is bind-mounted into the running caddy container
and served to the public edge on the next request.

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

```powershell
Push-Location frontend; npx vitest run src/services/ws/protocol.test.ts src/services/ws/ConnectionManager.test.ts; Pop-Location
```

Expected: 3 failed. The two `disconnectedStatus` cases fail on the missing export; the
ConnectionManager case fails on `expected null to contain '1006'`. Commit this alone.

Those same two files pass 52 tests in 6.0 s at HEAD, measured 2026-09-19, so a run that reports far
fewer collected tests than that is a collection failure rather than a red.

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

```powershell
Push-Location frontend; npx vitest run src/services/ws/protocol.test.ts src/services/ws/ConnectionManager.test.ts; Pop-Location
Push-Location frontend; npx tsc -b; Pop-Location
```

Expected: `Test Files 2 passed (2)`, 52 or more tests passed, and `tsc` silent at rc 0. The two
files are named rather than the directory because the directory-wide run is 64.2 s and dies at
Cline's 30 s kill; see the phase preamble. `tsc -b` is the broad check here - it type-checks every
file in the project, including the six `src/services/ws` test files this line does not run, so a
signature D4 breaks elsewhere still surfaces. The whole-directory `npx vitest run src/services/ws`
belongs to the dispatching session, alongside the whole pytest suite.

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

```powershell
Push-Location frontend; npx vitest run src/services/perf/longTasks.test.ts; Pop-Location
```

Expected: the suite fails to collect, `Failed to resolve import "./longTasks"`. Commit this alone.

`frontend/src/services/perf/` does not exist at HEAD, measured 2026-09-19, so D5 creates the
directory as well as the file. A `No test files found` result means the file landed somewhere else,
and it is not the red this step is after.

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

```powershell
Push-Location frontend; npx vitest run src/services/perf/longTasks.test.ts; Pop-Location
Push-Location frontend; npx tsc -b; Pop-Location
```

Expected: 3 passed, `tsc` silent at rc 0. The file is named rather than the directory for the same
reason as D4, even though `src/services/perf` holds only this one test file today: naming the file
is what keeps the command's cost fixed as the directory grows.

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

**4. After the window, count the server side. Two numbers, reported separately (H15).**

```powershell
docker compose -p booksmart logs --since 45m booksmart |
  Select-String -Pattern "ws\.client_disconnected", "WebSocket client connected" |
  ForEach-Object { if ($_ -match "ws\.client_disconnected") { "disconnect" } else { "connect" } } |
  Group-Object |
  Select-Object Name, Count
```

⚠️ **The form this replaced piped both patterns into one `Measure-Object` and printed their SUM,
which is the one number that cannot answer the question.** Connects and disconnects agreeing within
one is the reading; their total is 97 whether the split is 97/96 or 97/1, so the command returned a
figure that looked like a measurement and was compatible with both the fixed and the broken state.

Two things about what those patterns do and do not catch, both read at
`src/booksmart/websocket/server.py:582-656` on 2026-09-19:

- **Login-only clients are in neither count, and that is what makes the comparison fair.** An
  unauthenticated socket takes the early branch at `:589-602`, which logs `WebSocket login-only
  client connected` and returns before reaching the authenticated path. The connect pattern above
  does not match that line, because the literal has `login-only ` in the middle of it, and D2 puts
  `_log_disconnect` in the authenticated handler's `finally`, which a login-only socket never
  reaches. So both populations exclude the same clients. Do not "fix" the connect pattern to catch
  login-only sockets; that would count connects with no matching disconnect and manufacture the
  asymmetry this step exists to detect.
- **Both numbers are zero until D1 to D6 are deployed**, because `ws.client_disconnected` is a
  string D2 introduces and it exists nowhere at HEAD. Step 0 already says a zero here is a
  legitimate outcome to record. Check the freshness of the capture before reading anything into it:
  `docker compose -p booksmart logs --since 45m --timestamps booksmart | Select-Object -Last 1`
  must show a stamp inside the window.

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
| **The live contract every product subscribes to and emits on** | A3, C2, C3 | This is the outage's own mechanism. A wrong contract here is not a degraded feature, it is three dark products, and the failure is silent: every process stays up, every health check passes, and the tape simply stops. | A3 is a compose value with a one-command rollback that loses nothing (no persisted write). C2 is pinned by C1's **8 new test cases** and by the **80 existing tests** in the three files it touches, all of which must pass unchanged: 34 in `tests/test_roll_gate.py`, 19 in `tests/test_contract_state.py`, 27 in `tests/test_contract_calendar.py`, counted at HEAD on 2026-09-19, and 80 + 8 is exactly the `88 passed` C2's Verify expects. C3 is ordered so the persisted row is corrected BEFORE the recreate reads it. |
| **A production `UPDATE` on `public.active_contract`** | C3 step 4 | A write to production data, on the table that decides which contract boots. | Two rows, scoped by `and instrument='ESU6:CME'` so a concurrent change makes it a no-op rather than an overwrite; the `select` that precedes it IS the rollback; and the same statement reverses it. It is not a delete and not a purge. **Take the `select` output before running the update, and paste it into the task file.** |
| **A production container recreate of two product services** | A3, C3 step 5 | A recreate reads `.env.prod` at container CREATE, so anything staged in that file since the last create fires in full and in a different session than the one that wrote it (D305, 35.1 hours of tape). | The D340 discriminator runs first in A3 and is measured passing as of 2026-09-18. **Re-run it, because both sides move.** `--no-deps` keeps the shared spine out of it. |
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
3. **A red step passes.** C1 contains four arms that pass before the fix and are labelled as such,
   all four in C1 and none anywhere else: the three in its first command
   (`test_gold_does_not_roll_on_a_calendar_deadline`, and both arms of
   `test_an_unusable_fetch_on_a_live_index_contract_still_stands_down`) and the one in its second
   (`test_seed_carries_the_stamp_of_a_persisted_crossover`). They are guards rather than
   requirements. Any OTHER red arm passing means the test is not testing what it says.
4. **A command runs longer than 30 seconds.** Cline kills at 30,000 ms and opencode at 120,000 ms,
   and the Cline kill returns `Command failed: Command timed out after 30000ms`, which says nothing
   about the code. Every verification in this plan is file-scoped for that reason, and the phase D
   preamble shows what the wide form costs: `npx vitest run src/services/ws` is **64.2 s** while the
   two files it needs are 6.0 s. The whole-suite `PYTHONPATH=src python -m pytest tests -q`,
   `python -m ruff check --no-cache src scripts tests` and the directory-wide vitest runs belong to
   the dispatching session and must not be run from the leg. **Do not widen a file-scoped command
   here to "be thorough".**
5. **An edit would touch `.env.prod`, `config/`, `skills/`, `alembic/`, or run `npm run build`,
   `deploy.ps1`, `docker compose up`, `restart` or `exec`.** None of those is in any implementer
   step. If a step seems to need one, it has been misread.

### Escalation for the operator, and the two open questions

- **Phase A can be applied over the weekend and phase C cannot.** A is a compose value and a
  recreate; it is verifiable on the boot line and on history rows with the market shut. C ends in a
  deploy plus a database write and its verification wants live bars.
- **The first open question blocks nothing, and DF6 is why.** Whether HISTORY_PLANT still serves
  `ESU6` after expiry, and with what `rp_code`, cannot be probed from here: the plant allows one
  session per login and the bridge holds it. It used to gate step C4, and C4 is deleted. The
  deadline arm fires a week before expiry and skips the fetch entirely, so the gate never needs an
  expired contract's bars and the answer changes no code in this plan. It stays recorded as a note
  because it decides how urgent C is, not whether C is right.
- **The second open question is the whole of phase D.** Whether the replay burst stalls the browser
  main thread is unmeasured, and this plan deliberately ships no fix for it. If the Monday window
  returns "long tasks cluster at the reconnect", that is a new plan, not an amendment to this one.
- **GC's pin has two dates and nothing in this plan removes it (DF7).** The repo calendar's roll
  window for `GCZ6` opens **2026-10-23**; exchange first notice is **2026-11-30**. GC is excluded
  from the calendar deadline by design (DP9), and the volume gate cannot run while the pin stands
  (`roll_gate.py:134-135`), so the pin is what serves gold until somebody moves it. ⚠️ **The
  decision the operator faces is to RE-CUT the pin to the next liquid month, not to remove it.**
  Removing it hands gold to the boot seed, and from 2026-10-30 the calendar leg of that seed answers
  `GCG7`; C3 step 7 has the mechanism and the `public.active_contract` row a removal would have to
  write first (H5). B6's `contract.days_to_expiry` CRITICAL pages from about 2026-11-20 and is the
  backstop. A durable GC roll is an anti-goal here and becomes a `docs/work-inventory.md` row with a
  trigger date of **2026-11-13**, written at apply time.
- **A `Dnnn` is allocated at apply time, not now.** This leg allocated none. A3 needs one for the ES
  and NQ stopgap; C3 needs one for its removal. Grep `docs/work-inventory.md` for the highest
  `**Dnnn**`, take the next, and commit the append path-scoped immediately (D241). Two sessions share
  this working tree.
- **The CONTRACT block is undated on purpose.** It carries the literal `**FROZEN:** YYYY-MM-DD`. The
  operator dates it once the plan is settled and before the first implementation commit, after which
  `scripts/contract_freeze.py` refuses any edit to the block that is not a new `**AMENDED:** Dnnn`
  line in the same commit.

## Anchor check

Every FIND block above was counted against the file it names, at HEAD
`f4b3c1c3ed09e7054803fb7144fd39aa9207a689`, by `tasks/platform-freeze-find-count.py`.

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
   and still fails. **That tolerance is unused as the plan now stands**: after DF6 deleted C4, every
   block scores 1 at HEAD and no block relies on it. It is kept because the idiom is still in the
   REPLACEs and a later revision can reintroduce the case.

**The `earlier` filter is H4's fix and it is load-bearing, demonstrated rather than asserted.** A
block whose body appears only in a LATER fence must be reported unresolved, because "it is written
down somewhere in the plan" is not evidence that the tree contains it. Measured 2026-09-19: a
throwaway FIND for a `_f4b_h4_plant_probe` method that exists in no file was appended to this plan
with a REPLACE fence containing it, and the two instruments disagreed on the same document.

| instrument | row it printed for the plant | result |
|---|---|---|
| `tasks/platform-freeze-find-count.py` as shipped | `0 LF src/booksmart/core/roll_gate.py <== 0 earlier plan block(s) contain it` | `not_resolved=1`, exit **1** |
| the same file with `if ln < line_no` relaxed to `if True` (a scratchpad copy, H4's shape before the fix) | `0 LF src/booksmart/core/roll_gate.py <== 2 earlier plan block(s) contain it` | `not_resolved=0`, exit **0** |

The second row is the defect in one line: it reports two earlier containing blocks when there are
none, because it counted the plant's own fence and its REPLACE, both of which are later. The plant
was removed immediately and the table below is the run after its removal, which is why the row count
drops from 43 to 42.

Output, re-run 2026-09-19 from PowerShell after the round-2 fixes:

```
step  plan_line  HEAD  eol  target
A1         1044     1 CRLF  tests/test_compose_rollout_flags.py
A1         1069     1 CRLF  tests/test_compose_rollout_flags.py
A2         1157     1 CRLF  docker-compose.yml
A2         1185     1 CRLF  docker-compose.yml
B1         1441     1 CRLF  tests/test_contract_calendar.py
B1         1456     1 CRLF  tests/test_contract_calendar.py
B2         1522     1 CRLF  src/booksmart/core/contract_calendar.py
B3         1588     1 CRLF  tests/test_active_instrument_routing.py
B4         1666     1 CRLF  src/booksmart/core/active_instrument.py
B4         1694     1 CRLF  src/booksmart/core/active_instrument.py
B4         1723     1 CRLF  src/booksmart/main.py
B5         1785     1 CRLF  tests/test_monitoring.py
B5         1950     1 CRLF  tests/test_monitoring.py
B6         2020     1 CRLF  src/booksmart/core/active_instrument.py
B6         2042     1 CRLF  src/booksmart/core/active_instrument.py
B6         2104     1 CRLF  src/booksmart/monitoring/service.py
B6         2182     1 CRLF  src/booksmart/monitoring/service.py
B6         2202     1 CRLF  src/booksmart/monitoring/service.py
B6         2219     1 CRLF  src/booksmart/monitoring/service.py
C1         2387     1 CRLF  tests/test_roll_gate.py
C1         2544     1 CRLF  tests/test_contract_state.py
C2         2651     1   LF  src/booksmart/core/contract_state.py
C2         2677     1   LF  src/booksmart/core/contract_state.py
C2         2713     1 CRLF  src/booksmart/core/contract_calendar.py
C2         2744     1 CRLF  src/booksmart/core/contract_calendar.py
C2         2766     1   LF  src/booksmart/core/roll_gate.py
C2         2781     1   LF  src/booksmart/core/roll_gate.py
C2         2822     1   LF  src/booksmart/core/roll_gate.py
C2         2836     1   LF  src/booksmart/core/roll_gate.py
C2         2861     1   LF  src/booksmart/core/roll_gate.py
D2         3254     1 CRLF  src/booksmart/websocket/server.py
D2         3275     1 CRLF  src/booksmart/websocket/server.py
D2         3315     1 CRLF  src/booksmart/websocket/server.py
D3         3368     1 CRLF  frontend/src/services/ws/protocol.ts
D3         3415     1 CRLF  frontend/src/services/ws/ConnectionManager.test.ts
D3         3432     1 CRLF  frontend/src/services/ws/ConnectionManager.test.ts
D4         3464     1 CRLF  frontend/src/services/ws/protocol.ts
D4         3484     1 CRLF  frontend/src/services/ws/protocol.ts
D4         3503     1 CRLF  frontend/src/services/ws/worker.ts
D4         3517     1 CRLF  frontend/src/services/ws/worker.ts
D4         3542     1 CRLF  frontend/src/services/ws/ConnectionManager.ts
D6         3717     1 CRLF  frontend/src/main.tsx
D6         3736     1 CRLF  frontend/src/main.tsx

rows=43
not_resolved=0
```

**43 blocks and every one of them scores exactly 1 at HEAD.** `not_resolved=0`, exit 0. The count
went 43 -> 42 -> 43 and each move is accounted for: DF6 deleted C4's two blocks and C3's one while
C1 gained one for `tests/test_contract_state.py` (round 1), and **J3 added B5's second pair at
`:1950`, the `ActiveInstrumentProvider` import that was prose until 2026-09-19** (round 2). That
last one is the whole point of the finding: as prose it was invisible to this instrument, so
`rows=42` and `not_resolved=0` were both true and both said nothing about an edit the two DF8 arms
could not run without.

The HEAD above is `f4b3c1c3`, this leg's read commit, **nine** commits later than the `4db12dfb` an
earlier revision of this section named. Measured 2026-09-19:
`git rev-list --count 4db12dfb..f4b3c1c3` is `9`, and `git diff --name-only 4db12dfb..f4b3c1c3`
returns eleven files, every one of them under `tasks/` or `docs/`, so **no target file moved under
the instrument**. **Two sessions share this working tree, so check that for yourself rather than
taking it from here**, and re-run the instrument at whatever HEAD you are actually applying against.

The `eol` column is DF9's, and the two values it prints are the reason Gate 0 exists. Read it
against Gate 0's warning: the five `LF` rows are LF **in this shared working tree** and are CRLF in
a fresh `git worktree`, so this column describes the tree the instrument ran in and not necessarily
the one an implementer will edit.

Three things the instrument does not do, stated so nobody reads more into a green run than is there.
It counts the FIND side only; a REPLACE is not checked against anything. It resolves a block's target
as the last repo-relative path mentioned at or before the FIND paragraph, so a step that mentions a
second file between its paragraph and its fence would be scored against the wrong one - no step here
does, and the printed `target` column is what proves it, which is why the table is pasted whole
rather than summarised. And the line numbers drift with any edit to the plan above them, so re-run it
rather than reading these numbers.

**The first of those three was closed by a stronger instrument in review round 2, and the result is
recorded here rather than the instrument rebuilt.** The check above counts every FIND against
**pristine HEAD**, but an implementer applies the steps **in order**, so a FIND that an earlier
REPLACE in the same file had already broken would still print `1`. Three files carry FIND blocks
from two different steps, which is why this was worth testing rather than reasoning about:
`active_instrument.py` (B4 and B6), `contract_calendar.py` (B2 and C2) and `protocol.ts` (D3 and
D4). Leg F5 paired each FIND fence with its REPLACE fence and applied all 42 in document order to a
worktree at `86ccacb7`, re-reading the file from disk between blocks. Result: **`applied_bad=0`**,
every block `ok`. **No FIND depends on an earlier REPLACE.** Method and the per-block output:
`tasks/platform-freeze-fix-plan-review-r2-2026-09-18.md:58-76`. ⚠️ **That run predates J3, so it
covered 42 blocks and not the 43 above.** The block it did not see is B5's import pair, which
targets `tests/test_monitoring.py`; B5's other pair is the only earlier block in that file, it
inserts test methods around `test_collect_cycle_exports_allocated_blocks`, and it does not touch the
import header, so the pair is independent of it. Confirmed by applying both in order in this leg's
worktree: `applied=9, applied_bad=0` for B1 to B5, then `applied=6, applied_bad=0` for B6.

**The same round scored both pre-commit gates per step, and that result is recorded here too.**
`scripts/hooks/pre-commit` runs `scripts/comment_budget.py` and `scripts/test_hygiene.py`, and this
plan measures them for A1 and reasons about them for C2 and nowhere else. Both expose pure functions
over `(source, added_lines)`, so leg F5 applied each step in turn and scored the resulting diff with
the real gates rather than by reading: **`gate_problems=0`** across every step. Two rows print a
per-file share at or over the 50% cap (B2 at 50%, C2's calendar at 56%) and neither is refused,
because `over_share` applies the 10-line floor to the NET first; aggregated per commit, which is how
the gate actually scores, every step is under, with B4 at 27%, B6 at 25%, C1 at 37% and C2 at 27%.
No comment block exceeds 3 added lines, no docstring exceeds 15, and `test_hygiene` returns nothing
on any of the four test files. A2's nine-line YAML comment block is not scored at all, because
`comment_budget.findings` scopes its diff to `*.py`. Method and the per-step table:
`tasks/platform-freeze-fix-plan-review-r2-2026-09-18.md:78-112`. ⚠️ Same caveat as above: this was
scored before J3 and J1, so B5's `+147` line count now carries two more import lines and B6's verify
is three commands rather than one. Neither moves a comment or a docstring, so neither moves a gate
score; the B5 import REPLACE adds exactly **one** line and it is an `import`, which both gates score
as zero. Re-checked 2026-09-19 with the real gates in this leg's worktree, A2 plus B1 to B6 staged:

```
 docker-compose.yml                      |  18 ++++
 src/booksmart/core/active_instrument.py |  27 +++++-
 src/booksmart/core/contract_calendar.py |  17 +++-
 src/booksmart/main.py                   |   5 +-
 src/booksmart/monitoring/service.py     |  78 ++++++++++++++++-
 tests/test_active_instrument_routing.py |  38 ++++++++
 tests/test_contract_calendar.py         |  39 ++++++++-
 tests/test_monitoring.py                | 148 ++++++++++++++++++++++++++++++++
 8 files changed, 359 insertions(+), 11 deletions(-)

python scripts/comment_budget.py   -> no output, rc=0
python scripts/test_hygiene.py     -> no output, rc=0
```

`tests/test_monitoring.py` reads **148** added lines against the 147 leg F5 scored, which is the one
import line and nothing else. ⚠️ **This is one aggregate diff, not the per-commit scoring the gate
actually does**, so it is a check that J3 changed nothing rather than a re-run of leg F5's per-step
table. The `--stat` line is pasted with it on purpose: both gates PASS with empty output, so the
diff stat is what proves they had something to score.

## Review round 1, disposition

One row per finding in `tasks/platform-freeze-fix-plan-review-2026-09-18.md` and one per open
question, naming where in this plan it was answered. **This section is last in the file on purpose**:
anything inserted above the steps shifts every line number the anchor table prints, and the table
above is the one artifact that has to stay true.

The plan's own adjudication of the review is DF1 to DF10 in `tasks/platform-freeze-2026-09-18.md`;
where a finding was accepted in a form other than the one the reviewer proposed, that is a DF ruling
and the row says so rather than re-arguing it.

⚠️ **Review stops at two rounds (D564).** This is round 1. From round three a non-blocking finding
becomes a `docs/work-inventory.md` row with a trigger rather than a plan edit; a blocker still
blocks.

| # | grade | subject, in one line | where it is answered now |
|---|---|---|---|
| H1 | blocker | GC dates come from a repo calendar a month earlier than COMEX, and it is in no premise row | DF7. W5 carries both dates with the command; "Read this first" and the escalation bullet both give the pair; C3 step 7's date table is the operator-facing form |
| H2 | major | The one phase A command drops both `-f` files, contradicting W8 | A3's apply command carries `-f docker-compose.yml -f deploy/docker-compose.caddy.yml`; W8 is the note it is checked against |
| H3 | blocker | Deliverable 9 (C3+C4) cannot execute on any product, and its OPEN blocker probes a symbol the code never reaches | DF6. C4 is deleted with its deliverable; phase C is C1 red, C2 green, C3 runbook; the C-phase tests are written on ESU6 to ESZ6 |
| H4 | major | The instrument counts a block's own later REPLACE as evidence, so a FIND that exists nowhere can print clean | Fixed in `tasks/platform-freeze-find-count.py` (the `earlier = [b for ln, _, b in fences if ln < line_no]` filter). Demonstrated, not asserted, in the plant-and-remove table in "Anchor check" |
| H5 | major | Removing GC's pin after 2026-10-30 puts gold on GCG7, and C5 step 7 said the opposite | DF7. C3 step 7 rewritten: the four-row date table, the explicit correction of the old sentence, and the rule that the decision is to RE-CUT the pin rather than remove it |
| H6 | major | A3's "Before" checks omit the live bind mounts | A3's pre-checks carry the mount check, with W8's ordering reasoning |
| H7 | major | 29 of 43 FIND blocks are LF while most targets are CRLF, and the instrument normalises both sides | DF9. Gate 0 is the probe, run before any leg is dispatched; the instrument gained the `eol` column so the exposure prints per block; Gate 0 also carries the measured warning that a fresh worktree makes all 19 targets CRLF |
| H8 | major | Three stated expected test outcomes are wrong | A1 is now `2 failed, 17 passed, 2 skipped`; A2 is `21 passed`; C1 is `4 failed, 3 passed, 34 deselected` plus `1 failed, 1 passed, 18 deselected`; C2 is `88 passed`. Every one re-measured 2026-09-19 from this plan's own FIND/REPLACE text. The "Steps" preamble says the counts are the check and the seconds are not |
| H9 | blocker | C4 degrades the crossover, its control is calibrated on the early calendar, and C3 wrote a roll onto GCV6 as the expected answer | DF6 plus DF7. C4 is gone, so the degraded crossover is gone with it; no test in this plan rolls onto GCV6; the phase C preamble states in as many words that gold has no arm here and names what covers it instead |
| H10 | major | C2 adds a second roll-writing source and does not update the one place that reads the source, so every deadline roll loses D13's marker | C1 gained a second FIND/REPLACE pair, the seed-stamp arm in `tests/test_contract_state.py`, committed red one step before the constant exists; C2's H10 half changes the ternary in `contract_state.py` to a two-member tuple, with three mutation rows pinning it |
| H11 | major | B4 hands the implementer a 37.2 s command, which Cline kills at 30 s | B4's verify is file-scoped. Every implementer-facing command in this plan was re-timed; the phase D preamble carries the table |
| H12 | major | Nothing in phase B asserts the CRITICAL actually fires; the test asserts the shape of `_THRESHOLDS` | B5 is **eight** arms, each asserting an emitted alert or a flushed gauge rather than the table, and B6's mutation table is **14** rows. Counted 2026-09-19, and the count corrects a "13" an earlier status line carried |
| H13 | major | `contract.push_disagreement` cannot leave 0.0 while a pin is set, and once it can it latches | DF8, and both halves are pinned by a test in B5 rather than by prose. `test_a_push_disagreement_is_visible_while_a_pin_is_set` drives a real bridge push through `_on_feed_front_month_change` under a `GCZ6:COMEX` override and asserts the gauge reads 1.0; `test_the_disagreement_clears_when_the_bridge_agrees_again` pushes back to agreement and asserts 0.0, so **there is no latch** |
| H14 | major | The CONTRACT's checks run five test files; eight others exercise symbols this plan changes | B6's Verify gained `tests/integration/test_monitoring_thresholds.py`, measured at 12 passed in 6.3 s. The Risks section now states the exact bound: 8 new cases over 80 existing, counted at HEAD |
| H15 | major | D8 step 4's count command sums both patterns into one number | Replaced with a `Group-Object` form that prints the two names and counts separately, plus the login-only-clients explanation and a `--timestamps` freshness check |
| H16 | minor | The deadline roll advances one contract per cron run, and the plan does not say so | Stated in the phase C preamble as a declared limitation, with what it means for a product several contracts stale |
| H17 | minor | Six frontend commands use `&&`, which PowerShell 5.1 rejects | All six replaced with `Push-Location`/`Pop-Location` and one command per line; fences relabelled `powershell` |
| Q1 | open question | Does Cline's edit tool normalise line endings before matching a FIND? | Unresolved by design and it is why Gate 0 exists: Gate 0 answers it empirically for whichever tool is actually dispatched, before any step runs. The dispatching session owns it |
| Q2 | open question | The deadline roll commits without checking the candidate trades, so a bridge that cannot subscribe is invisible | Recorded as a risk rather than closed. B6's `contract.days_to_expiry` CRITICAL is the backstop one contract later, which is the reviewer's own framing, and a bar-presence check on the new contract is out of scope for this plan |
| Q3 | open question | Is `_collect_contract_metric`'s `except Exception: return` the right disposition? | **DF10 overruled it: a contract check that throws must be visible, and the plan obeys that in full.** `_collect_contract_metric` narrows its `except` to `(RuntimeError, AttributeError, KeyError, ValueError)` and publishes a SECOND gauge, `contract.metric_failed`, carrying a CRITICAL `_THRESHOLDS` rule, pinned by two red arms in B5 (`test_a_contract_check_that_throws_is_loud`, `test_a_failed_contract_check_pages_at_critical`). The choice of a second gauge over a sentinel value is DP14. ⚠️ This cell read "left as the plan had it, quiet rather than loud" until 2026-09-19 and that was false in three ways at once (J2): the plan is loud, the disposition was not the planner's to take, and the row credited a reviewer's ungraded question rather than the binding ruling that settled it. A reader trusting the old cell would have concluded DF10 was disobeyed and "fixed" the plan back to the form DF10 refused |
| Q4 | open question | Target (d) unfinished: the consumers still keyed on ESU6/NQU6 were not enumerated | **W19**, written this leg. Eight non-test production hits, all comments, docstrings, provenance notes or mock data; `main.py:_on_instrument_change` is the single fan-out; the pin does not use it, because a recreate restarts the process and `commit_roll` fires no listener when `old is None` |

**Two things this leg found that the review did not**, recorded here because they are the same class
of defect the review was looking for and both would have stopped an implementer.

1. **`npx vitest run src/services/ws` takes 64.2 s wall**, over Cline's 30,000 ms hard kill, because
   jsdom sets up per file. The narrow form is 6.0 s. This is H11's defect in a second place, and the
   review's H11 named only the Python side. Every vitest line in phase D now names its files, and
   the phase D preamble carries the measurement.
2. **The phase C preamble still promised GC the arm DF6 deleted**, three sections away from the
   deleted step, which is exactly how a contradiction survives a revision. Corrected, with what
   covers gold instead named in the same paragraph.

## Review round 2, disposition

One row per finding in `tasks/platform-freeze-fix-plan-review-r2-2026-09-18.md`, as adjudicated in
the "Adjudication of leg F5, plan review round 2" table of `tasks/platform-freeze-2026-09-18.md`
(J1 to J9, plus ruling DF11). **The grade column is the adjudication's, not the reviewer's**, and
where the two differ the adjudication is what this leg applied.

⚠️ **This is round 2, so review is CLOSED on this plan (D564).** From round three a non-blocking
finding becomes a `docs/work-inventory.md` row with a trigger rather than a plan edit; a blocker
still blocks. No further review leg is scheduled: the dispatching session closes the plan after
this one, and there is no third pass in which a missed correction gets picked up.

The last column is a command that shows the fix is on disk. Every one was run from the repo root on
2026-09-19 against the working tree and returned the line numbers given beside it. **Line numbers
move and the match string does not**, which is why the command is the citation and the number is
only a convenience, the same rule the anchor table above runs on. Several of these patterns also
match this table's own cell, since the cell quotes the string it is searching for; the line number
given is the one that matters.

⚠️ **Read the HITS, never the count, and this table caught a live example of why while it was being
written.** The J7 row first said the negative check returned **0 hits**, on a Bash
`grep -niF "frames sent"` that returned empty. Re-run in PowerShell the same minute, the true answer
was **three**, all three of them the plan explaining that frames sent is dropped. Two separate
failure modes met in that one cell: the Bash tool's silent stdout loss, which is the third mode in
`AGENTS.md`'s blocked-probes entry and makes an empty return indistinguishable from a real zero, and
the older error of reading a count as a verdict. A zero here would not have meant what it looked
like even if it had been true, because the correct requirement is that **no step, test or mutation
row promises frames sent**, not that the phrase is absent. Whoever re-runs these: use PowerShell,
and open the hits.

| # | grade | subject, in one line | where it is answered now | command that shows it |
|---|---|---|---|---|
| J5 | blocker | Phase A's final check reads `source = 'live'`, which a HEALTHY product returns zero of once the nightly heal has rewritten the label, so the runbook's success check fires on a working restore | A3's final check reads row TIMING: `count(*) filter (where created_at - timestamp < interval '3 minutes') as written_live`, the same discriminator `scripts/tape_coverage.py:36` uses, with a comment saying what `source` actually means. `GCZ6` rides in the same query as the **concurrent control**, so "restore failed" (GC present, ES and NQ absent) is distinguishable from "market shut" (all three absent). Both cases are pasted, measured, with the `source='live'` counter-example beside them. Ripples: W11 gained the decay warning and its re-run, W13 gained one line saying what its four counts measure and keeps them as a record, the Premises row split into five one-claim rows, and "Read this first" now says neither product has written a minute bar **of any kind** since `13:29Z` rather than no `live` bar | `Select-String -Path tasks\platform-freeze-fix-plan-2026-09-18.md -SimpleMatch -Pattern "written_live"` -> 5 hits, `:1339 :1343 :1350 :1364 :1395` |
| J1 | major | B6's verify is one 30.9 s line, over Cline's 30,000 ms hard kill | Split into three commands, worst measured 5.5 s, 5.3 s and 0.2 s. The six-row timing table gives three runs of each, including the old single line and round 2's own numbers for it. The whole-file `tests/test_monitoring.py` run moved to the dispatching session's gate list, where the CONTRACT's 13-file check already covered it. `:861` and `:2891` checked for the same command; the Steps preamble and the phase D `tsc -b` claim both corrected to carry the **1.9x** spread two sessions measured on one host, which is why a single timing is not evidence of safety | `Select-String -Path tasks\platform-freeze-fix-plan-2026-09-18.md -SimpleMatch -Pattern "**split 1**"` -> `:2295` |
| J2 | major | The Q3 disposition row says the plan left `_collect_contract_metric` quiet, which is the opposite of what the plan does and of what DF10 ruled | Q3's cell rewritten to name DF10 as the thing that settled it, the narrowed `except (RuntimeError, AttributeError, KeyError, ValueError)`, the second `contract.metric_failed` gauge, its CRITICAL rule, the two red arms in B5 and DP14 for the gauge-over-sentinel choice. The old sentence is kept visible in the same cell with what a reader trusting it would have done | `Select-String -Path tasks\platform-freeze-fix-plan-2026-09-18.md -SimpleMatch -Pattern "DF10 overruled it"` -> 2 hits, `:18` (STATUS) and `:4230` (the Q3 row) |
| J3 | major | B5's import is prose the instrument cannot count, so the step's green depends on an edit nothing anchors | The import is a real FIND/REPLACE pair on lines 12-16 of `tests/test_monitoring.py`, with a paragraph saying why. The instrument's row count went **42 -> 43**, which is the pair being counted rather than asserted. B5's red was re-proven in a scratch worktree with the import in place: `7 failed, 1 passed, 106 deselected in 7.38s`, the two DF8 arms failing on `KeyError: 'contract.push_disagreement'` and not on `NameError`, so the red is still red for the stated reason. B6's green no longer depends on an unanchored edit | `PYTHONPATH=src python tasks/platform-freeze-find-count.py` -> `rows=43`, `not_resolved=0`; and `Select-String ... -SimpleMatch -Pattern "Why this is a FIND/REPLACE pair"` -> 1 hit, `:1969` |
| J6 | major | The operator-facing table says one `Dnnn` row at apply time; the plan needs two, and the second is the one a reader of that table alone would skip | Phase A's "What the operator decides" cell names both: (1) the ES and NQ stopgap pin, removal trigger phase C or **2026-12-11**, removal hazard retiring the `public.active_contract` row first; (2) the DF7 row saying gold has no durable roll and B6's CRITICAL is its only backstop, trigger **2026-11-13**. Both are written out again in A3's Record section | `Select-String -Path tasks\platform-freeze-fix-plan-2026-09-18.md -SimpleMatch -Pattern "Allocate **two**"` -> `:202` |
| J7 | major | Deliverable 10 promises "frames sent" and a `wasClean` the server protocol does not have | **DF11.** Deliverable 10 takes the ruling's wording verbatim: the server logs every disconnect once, with close code, reason and connection duration, **from the `finally` arm so a clean close is recorded too**. `wasClean` stays with deliverable 11, which is the browser, where it exists. "Frames sent" is dropped rather than deferred, and the phase D preamble says why in one paragraph. No step, test or mutation row still promises it | `Select-String ... -SimpleMatch -Pattern "so a clean close is recorded too"` -> 1 hit, `:151`. The negative is **not** a zero: `-Pattern "frames sent"` returns `:23`, `:3116` and `:3123`, and all three are the plan saying it is dropped (`:3116` quotes the old deliverable, `:3123` is the DF11 paragraph). Read the hits, do not count them |
| J4 | minor | The OPEN blocker cites "Deliverable 13", a number that moved when DF6 deleted C4's deliverable | Corrected to **Deliverable 12**, with the old number and the reason it shifted kept in the same sentence so a reader of the round-1 plan is not left guessing. 13 is the host sampler, D7 | `Select-String ... -SimpleMatch -Pattern '(This read "Deliverable 13" until 2026-09-19'` -> 1 hit, `:828` |
| J8 | minor | The 13-file check is described as thirteen files with no account of which are new | Reworded to "the six the plan edits, and the seven that already exist", so the count is derivable from the sentence rather than trusted | `Select-String ... -SimpleMatch -Pattern "the six the plan edits, and the seven"` -> 1 hit, `:160` |
| J9 | minor | C3 step 2 cites pre-phase-A line numbers in `docker-compose.yml`, which phase A itself moves | Rewritten to find the two blocks **by service name**, with the measured before/after line table and a warning that the surrounding compose comment is falsified by A2, so an implementer matching on the comment rather than the service lands in the wrong block | `Select-String ... -SimpleMatch -Pattern "Find those two by service name, not by line number"` -> 1 hit, `:2960` |

**Kept from the reviewer's "beyond the brief", as the adjudication directed.** Both results are one
paragraph each in "Anchor check", citing the round-2 report for the method; **the instruments
themselves were not rebuilt**, which is the adjudication's word and the reason these two paragraphs
are a record rather than a measurement this leg made.

- The sequential applier: `applied_bad=0`, every block arriving CRLF (`:4147`).
- The gate scanner: `gate_problems=0` (`:4160`).

⚠️ **One trap in running the commands above as a loop, found while running them: PowerShell variable
names are case-INSENSITIVE, so `$P` and `$p` are the same variable.** A `foreach ($p in $pats)` over
a path held in `$P` silently rebinds the path to the pattern, and `Select-String` then reports
`Cannot find path ... because it does not exist` naming your search string, which reads as a broken
pattern rather than a clobbered path. Use distinct names.
