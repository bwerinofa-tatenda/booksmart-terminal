# D573 review: signal levels crossed on every print (final gate, single leg)

```
STATUS: in progress
LAST UPDATED: full report written (verdict, cull, 8 verified and 2 refuted findings, G1-G15);
              only the flip of STATUS to complete remains
TOOLS: Bash works. The resume probe echoed probe-w8n4z2-1789801665, the side-effect file
       probe_w8n4z2.txt in the session scratchpad reads back that exact token, and git rev-parse
       answered 31f2ae84...; in the final segment Bash printed the bench rows, git counts and the
       guard_final.py results. Earlier probes (bashprobe-trk7q2z.txt, bashprobe-resume-k4m9x.txt,
       bashprobe-resume2-p8v3n.txt) also read back. PowerShell works. Read, Grep, Glob and Write
       work; there is no Edit tool, so this file is rewritten whole each time. Production DB reads
       (docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql ...): 5 attempts,
       1 refused by the permission classifier (the first, a 45-day query), 4 permitted.
LEGS: opus: this leg; codex: not run (no access)
CONFIRMED: F1, X1 (narrowed), F3, F4, X3, X5, F5, X2. REFUTED: F2, X4.
OUTSTANDING: none in this review; the dispatcher's actions are under "Dispatcher notes"
```

Subject: branch `tracker-intra-second`, worktree
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-tracker`, range `436f27bb..31f2ae84`:
`5ab953a5` prefactor, `6799d848` red, `c5c32183` green, `31f2ae84` future-import restore. Plan:
`tasks/tracker-intra-second-2026-09-18.md` (main tree). Every `file:line` below is at `31f2ae84`
unless it names another file in the main tree. This is review round 1.

Shape: one strong leg at max. Codex was not dispatched because this account has had no Codex access
since 2026-09-12, per the dispatching session. **This is not a two-model council**, and no finding
here was cross-checked by a second model.

## Verdict

**APPROVE WITH FIXES** (single leg; Codex not run).

The D573 change is correct on the live path. Stops and targets are now crossed on every print, and
the three level tests kill every partial fix except S3, which is the mirror half of an expression
S5 already pins. Stop-first ordering, hit idempotence, CLOSED on a full ladder and the skip of
non-ACTIVE signals are each still pinned by a killed mutant (L1 to L4). Double-publish and
reordering are refuted (F2). The `exchange_timestamp=None` branch is unreachable from the one
caller (F5). Every CONTRACT check passes (G1 to G5), and no anti-goal is violated: the range touches
exactly the three planned files.

No blocker. The two majors are both latent, and both are about what surrounds D573 rather than the
crossing logic itself. F1 is a telemetry defect D573 introduces, inert only because no live signal
carries a placement path today, and the record that accepts it rests on a premise row that
overstates and a trigger that is not linked to the plan that will pull it. X1 is a pre-existing roll
defect in the same tracker, which a step of another plan is about to make reachable.

Fix before merge (all inside the frozen CONTRACT; none changes the test count):
1. **F3**: replace the guard's body with the text quoted in F3 (mutation-tested, G15).
2. **F4**: the comment at `src/booksmart/main.py:6550-6551`.
3. **F1 records**: split premise row `:121`, amend the D573 row's trigger, and cross-link the parse
   plan with a done criterion that fails on the defective state.
4. **X2, X3, X5**: one line each in the D573 row and the plan.

Rows with triggers (outside this CONTRACT):
5. **X1**: to the freeze plan's phase C, before any roll can happen with a signal open.
6. **The S3 and O1 tests**: each adds a test, so the count leaves 8,233; that needs
   `**AMENDED:** Dnnn` in the CONTRACT or a `docs/work-inventory.md` row.
7. **F1's code model**, at its trigger.

## Cull

opus: 10 findings written up, 8 verified (F1, X1, F3, F4, X3, X5, F5, X2), 2 refuted (F2, X4).
One verified finding was narrowed during verification: X1's false-crossing half cannot come from the
daily roll-gate cron, which fires inside the CME daily halt. A further 12 hypotheses were checked
and produced no finding (listed below). Severity of the verified set: 2 major (F1, X1, both latent),
4 minor (F3, F4, X3, X5), 2 informational (F5, X2), 0 blocker.

codex: not run (no access), 0 findings. There are no cross-leg disagreements to adjudicate.

## Findings

### F1 [opus] [major, latent] A production STOP or CLOSE on an off-grid print leaves `placement_path` non-terminal, and the record that accepts this rests on an overstated premise and an unlinked trigger

**Where.**
- `src/booksmart/ai/orchestrator.py:4147-4151` computes `sample_path` once per call; `:4170` runs
  the sampler only when it is true; the stop check (`:4177-4195`) and the target and CLOSED logic
  (`:4197-4224`) now run on every print.
- `:4158` skips every signal whose status is not ACTIVE, so once production flips a signal to
  INVALIDATED (`:4181`) or CLOSED (`:4223`) on an off-grid print, the sampler never sees it again.
- `observe_terminal` has one production caller, `:1237`, for REVERSED only. Nothing terminalises a
  path on a production STOP_HIT or CLOSE. Before D573 nothing had to: production and the sampler
  acted on the same grid print, with the sampler first (`:4167-4173`), and the sampler's own stop
  and ladder checks (`src/booksmart/signals/path_metrics.py:280-294`) fired on that print. The
  sampler's stop check fires in PENDING_ENTRY as well (`:280-286`).

**Failure scenario, run (G6).** LONG, stop 4447, T1 4453, T2 4456, zone 4449 to 4451. Grid print
4449.00 at 1.0 s, then 4446.90 at 1.4 s. Production publishes STOP_HIT at 1.4 s and flips the
signal to INVALIDATED; the path stays ACTIVE with 2 samples and `min_price` 4449.0, for good. Under
the base tracker the same tape leaves the path TERMINAL STOP_HIT with `min_price` 4446.5. The same
happens to a path still in PENDING_ENTRY (scenario B) and to a ladder closed off-grid (scenario C).

**Consequences.**
1. The dashboard badge (`frontend/src/features/intel/PlacementSection.tsx:40-46`) shows ACTIVE or
   PENDING ENTRY on a signal that stopped out or closed.
2. `scripts/replay_signal_construction.py` replays the first-print grid, folds the next grid print
   into its extrema and reaches the terminal the live path missed. Its `extrema_discrepancy`
   (`:341-344`) then fires on A and C, where the stored telemetry is faithful to what the live path
   sampled, and stays quiet on B, where the whole terminal is missing. It is both a false alarm and
   a miss.
3. A PENDING path is never terminalised at all (B): the horizon (`path_metrics.py:258-269`) and
   ENTRY_NOT_TOUCHED (`:300-307`) are evaluated only inside `observe`, which the status gate now
   blocks.

**Why this is a finding although the plan records the consequence** (plan `:135-140`).
- *Population today, measured (G11, G14):* 0 of the 102 `booksmart_data.signals` rows of the 14
  days to 2026-09-19 carry `placement_path`. Every row with an `ai_provider` is `mech` (72); the
  other 30 are episode rows with no status and no levels. So the plan is right that it is inert
  today.
- *But premise row `:121` is two claims under one label.* "The placement path is never attached to
  a mech signal" is a mechanism, and it is correct for the mech candidate
  (`orchestrator.py:4271-4273` returns when the entry-zone bounds are None). "So its sampling is
  inert on the live path today" is a population claim labelled mechanism, and the code does not
  support "never" for live signals. With the mech flags on, `generate_signal` still falls back to
  the LLM micro when the directive's producer is not `mech` (`orchestrator.py:1398-1452`;
  `directive_producer` at `:329-331`), that response's Entry Zone line is parsed by
  `_reparse_entry_zone_bounds` (`:228-250`), and `_init_placement_path` (`:1813-1815`) attaches a
  path. `tasks/placement-path-parse-plan.md` records the same route (P12, `:42`) and that 27 LLM
  rows carried paths from 2026-07-20 to 2026-08-04 (P17 and P18, `:47-48`). The measurement says
  the route did not fire in 14 days; it does not say it cannot.
- *The trigger is not linked to the plan that will pull it.* The D573 row
  (`docs/work-inventory.md:597`) says the defect is inert "while no mech signal carries a path,
  revisit when one does". `tasks/placement-path-parse-plan.md` is written and unimplemented, its
  goal (`:15`) is a path on every mech LONG and SHORT, it never mentions D573, and its done
  criterion 5 (`:23`) accepts a path in state ACTIVE. When it lands, this defect activates on every
  mech signal and that plan's own acceptance check passes on the defective state. The LLM route can
  activate it sooner, with no plan at all.

**Fix.** Records now; code at the trigger, because the anti-goals forbid touching
`SignalPathSampler` and the replay.
1. Split row `:121` into three rows: (a) *mechanism*: the mech candidate carries no entry-zone
   bounds, cited as it is; (b) *measured*: 0 of 102 rows in the 14 days to 2026-09-19 carry
   `placement_path`, with the query, for example
   `select count(*) filter (where payload ? 'placement_path'), count(*) from booksmart_data.signals where generated_at >= now() - interval '14 days'`;
   (c) *mechanism*: the LLM-micro fallback can attach a path today (`orchestrator.py:1398-1452`,
   `:1813-1815`), with the parse plan's P17 and P18 as history.
2. Amend the D573 row's trigger from "a mech signal" to "any live signal carrying
   `placement_path`".
3. Cross-link D573 and the parse plan in both directions, and give the parse plan a done criterion
   that fails on the defective state, for example, expected 0:
   `select count(*) from booksmart_data.signals where payload->>'status' in ('INVALIDATED','CLOSED') and payload ? 'placement_path' and payload->'placement_path'->>'state' <> 'TERMINAL'`.
4. At the trigger: change the `:4158` gate for the sampler only, so grid prints keep feeding a path
   that is not TERMINAL after production stops or closes the signal. That is the plan's stated
   direction (`:139-140`). Land it with the O1 test (F3; it kills a mutant the suite lets through,
   G7) and a replay comparison of terminal reasons, not only extrema.

### X1 [opus] [major by impact, latent, pre-existing, outside D573] At a live roll, new-contract prints are crossed against old-contract signals, and old-contract signals are never crossed again

**Mechanism.**
- The roll gate (`src/booksmart/core/roll_gate.py:174`) calls `commit_roll`
  (`src/booksmart/core/active_instrument.py:450-485`), which fires the listeners at `:484` through
  `_fire_change_listeners_sync` (`:624-644`). An async listener is scheduled with `create_task`
  (`:635`) and not awaited.
- The listener `_on_instrument_change` (`src/booksmart/main.py:2700-2776`, registered at `:2778`)
  first awaits `_unseed_then_roll` (`:2716`), which calls `feed.roll_contract` (`:300`).
  `NatsFeed.roll_contract` (`src/booksmart/feeds/nats_feed.py:679-728`) subscribes the new
  contract's trade, bbo and mbp subjects first (`:707-717`), then publishes the roll command
  (`:719-725`). A new-contract TradeEvent carries its own symbol (`:1279-1280`).
- The listener then awaits `bar_feed.on_instrument_change` (`main.py:2732`), the volume-profile
  save (`:2743`) and `get_latest` with `_refresh_naked_pocs` (`:2750-2752`), and only then sets
  `active_instrument = new` (`:2764`).
- The feed loop (`:6485-6556`) has no instrument filter and passes `active_instrument`, still the
  old label until `:2764`, together with the print's price (`:6552-6556`).

**Two consequences.**
1. *False crossing.* Every new-contract print that reaches the feed loop inside that window is
   crossed against the ACTIVE old-contract signals. The two contracts trade apart by the calendar
   spread, so a LONG can take a false TARGET_HIT and a SHORT a false STOP_HIT (or the reverse,
   depending on the spread's sign). Each one is published as a `SignalUpdated` to Telegram and
   persisted. The spread's size is illustrative, not measured.
2. *Zombies.* After `:2764`, a signal whose `instrument` is the old label fails `:4160` on every
   print, so it stays ACTIVE and never gets an outcome. This is deterministic at any roll with a
   signal open.

**Narrowed during verification.** The daily cron fires at 21:15 or 22:15 UTC, whichever is 17:15 ET
(`main.py:155-180`). That is inside the CME daily halt for GC, ES and NQ, 17:00 to 18:00 ET (the
exchange's published hours, not measured here), so on that route no print arrives in the window and
only the zombie half can occur. The false-crossing half needs the startup catch-up
(`main.py:6362`) to roll during trading hours. That is possible, because processes start at any hour
here: the product containers last started at 2026-09-19T05:08:48Z, inside the overnight session.
Whether the listener task finishes before the feed loop starts consuming is a race I did not
measure.

**D573's effect on it:** under a second of timing. The first new-contract print is now acted on,
rather than the first one that is also first in its second. The defect is not D573's.

**Reachability today, measured (G12): none.** GC carries a contract override, so `RollGate.run`
returns at `roll_gate.py:134` (D10). ES and NQ run with `ROLL_GATE_ENABLED` false and no override,
so nothing moves their contract; the boot seed's first observation fires no listener
(`active_instrument.py:469-473`). It becomes reachable when step 2 of
`tasks/platform-freeze-fix-plan-2026-09-18.md` (`:2987-2990`) arms `ROLL_GATE_ENABLED` on
booksmart-es and booksmart-nq. That plan's fan-out inventory (`:707-722`) omits the signal tracker,
and its conclusion that no code path carries the old symbol forward (`:731-734`) does not hold for
`_active_signals` or for the feed loop's argument. At that first roll no ES or NQ signal is ACTIVE
(G11), so the first real exposure is a later roll with a signal open.

**Fix** (phase C of the freeze plan, not this contract):
1. In the feed loop, skip `check_signal_levels` when `event.instrument != active_symbol`
   (`active_symbol` is set at `:2765`), or pass the print's own contract label. Check the label
   format in synthetic and replay mode first.
2. Decide in `_on_instrument_change` what happens to old-contract ACTIVE signals (close them with a
   recorded reason, or carry them to the new contract across the spread), and add the tracker to
   the freeze plan's inventory.
3. Add a roll-seam test: an ACTIVE LONG on the old label and a new-contract print past its target
   inside the roll window, asserting no TARGET_HIT.

Trigger: before freeze-plan step 2 runs with any signal open, and in any case before the first live
roll.

### F3 [opus] [minor] The sampler guard counts samples and pins nothing about which prints were sampled

**Where:** `tests/ai/test_orchestrator_lifecycle.py:732-757` asserts `captured == []` (`:755`, with
no failure message) and `sample_count == 2` (`:756-757`). The data already places off-grid extremes
(4451.50 at 0.2 s, 4448.00 at 0.4 s), but no assertion reads the extrema, the last sample or its
time, so a key that samples the right number of wrong prints passes.

**Failure scenario, run (G7).** A `round()` key (K2) moves the second boundary to the half second.
The guard's first print sits at epoch second 1789408827.1, so the 0.4 s print at ...827.5 rounds to
...828 and opens a new second: the path samples the off-grid 4448.00 and skips the real grid print
at 1.0 s, still takes 2 samples, and the guard stays green. A minute-blind key (K1,
`exchange_timestamp.second`) and a wall-clock sample time (K7, `sample_ts = now` at
`orchestrator.py:4155`) survive the same way.

**Fix, inside the contract** (no new test, so the count stays 8,233). Replace lines 750-757 of
`tests/ai/test_orchestrator_lifecycle.py`, from `prints = ((0.0, 4450.50), ...` through the
`assert samples == 2, ...` line, with:

```python
    prints = (
        (0.0, 4450.50), (0.2, 4451.50), (0.4, 4448.00), (0.6, 4450.00),
        (1.0, 4450.20), (61.0, 4450.30),
    )
    for seconds, price in prints:
        await orch.check_signal_levels("GCM6", price, _at(seconds))
    await _drain()

    assert captured == [], f"no print here crosses a level: published {captured}"
    path = sig["placement_path"]
    taken = (path["sample_count"], path["min_price"], path["max_price"], path["last_sample_price"])
    assert taken == (3, 4450.20, 4450.50, 4450.30), (
        f"first print of each exchange second (0.0 s, 1.0 s, 61.0 s): "
        f"(count, min, max, last) was {taken}"
    )
    last_at = datetime.fromisoformat(path["last_sample_at"])
    assert last_at == _at(61.0), f"last sample stamped {last_at}, not the 61.0 s print's time"
```

That exact text was built into a copy of the lifecycle file and run (G15): ruff clean; 30 passed at
green; at red exactly the three level tests fail and the guard passes, as the CONTRACT's red check
requires; K1, K2 and K7 are each killed by the guard alone; K4 and K5 still survive (K4 is
equivalent on in-order input, K5 is unreachable from the live caller). The persisted path is a
payload the dashboard and the replay read, so these are seam assertions, not private-state ones.

**Outside the contract** (each adds a test, so the count moves off 8,233 and needs
`**AMENDED:** Dnnn` or a row). Both were run in scratch form (G10, G13), with that file's helpers
(`_make`, `_short`, `_long_with_path`); moving them into the lifecycle file means
`_make_orchestrator`, `_short_signal` and the guard's own arrange.
- *S3, a SHORT target touched inside a second.* It kills S3 and fails at red on an empty publish
  list, as a level test should. Low value: the SHORT branch is the other half of the expression at
  `orchestrator.py:4205` whose LONG half S5 already pins.

  ```python
  async def test_short_target_touched_inside_a_second_publishes_target_hit():
      orch, captured = _make()
      sig = _short()
      orch._active_signals[sig["id"]] = sig

      await orch.check_signal_levels("GCM6", 4449.50, _at(0.0))
      await orch.check_signal_levels("GCM6", 4447.00, _at(0.5))
      await _drain()

      hits = [(e.update_type, e.target_index) for e in captured]
      assert hits == [("TARGET_HIT", 0)]
  ```

- *O1, the path terminalises with production on a grid stop.* It kills O1 (`stop=None` passed to
  the sampler at `orchestrator.py:4314`), which the whole suite lets through today. Pre-existing
  gap; it belongs with F1's code fix.

  ```python
  async def test_path_terminalises_with_production_on_a_grid_stop():
      orch, captured, sig = _long_with_path()

      await orch.check_signal_levels("GCM6", 4450.50, _at(0.0))
      await orch.check_signal_levels("GCM6", 4446.90, _at(1.0))
      await _drain()

      assert [e.update_type for e in captured] == ["STOP_HIT"]
      path = sig["placement_path"]
      assert (path["state"], path["terminal_reason"]) == ("TERMINAL", "STOP_HIT")
  ```

  Both need failure messages added when they move, per the test doctrine.

### F4 [opus] [minor] Stale comment at the only call site

**Where:** `src/booksmart/main.py:6550-6551` reads "Cross active signals for TARGET_HIT / STOP_HIT;
the orchestrator decides which prints it acts on." The prefactor wrote it and it was true there;
after green the orchestrator acts on every print and decides only which prints it samples.

**Failure scenario:** the feed loop has no test (plan `:141-142`, M5), so a reader who takes the
comment at its word and restores a throttle here reverts D573 with the whole suite green.

**Fix:** "Cross active signals for TARGET_HIT / STOP_HIT on every print; the orchestrator samples
the placement path once per exchange second."

Record only, because the anti-goals forbid touching `SignalPathSampler`: `path_metrics.py:11` ("the
once-per-second ``check_signal_levels`` seam") and `:215` still describe the seam as once per
second. Pre-existing and not D573's: the lifecycle test module's docstring (`:13`) says
`check_signal_levels` "is sync".

### X3 [opus] [minor] "The replay stays an exact mirror" overstates it

**Where:** plan `:130-131`. The replay applies the same grid rule, but three pre-existing
differences mean the sampled prints are not guaranteed to be the same prints:
1. *Order.* The replay reads stored prints ordered by `ts` (`replay_signal_construction.py:65-69`);
   the live path samples in arrival order, and prints that share a `ts` have no defined order in
   the query.
2. *The emission second.* The throttle slot is process-wide and is taken by the first print of
   every second, before and after emission, so the live path cannot sample the rest of its own
   emission second. The replay's window starts at the emission time (`:719-723`), so it samples the
   first stored print at or after emission in that second.
3. *Tape holes.* The replay reads `public.trades` where `source = 'live'`; project records hold
   that the table has permanent holes inside RTH (not re-measured here).

**Failure scenario:** a reader trusts "exact mirror" and treats any replay-versus-live sample
difference as a live-path fault, when the emission-second difference alone produces one on most
signals.

**Fix:** "The path sampler still takes the first print of each second, so the replay applies the
same grid rule." Optionally the same for the pre-existing comment at `orchestrator.py:4153-4154`
("reconstructs the identical once-per-second samples").

### X5 [opus] [minor, record] The CPU premise's "at most" is not the plan's own worst row

**Where:** plan `:124` says checking every print "costs at most 405 x 10.62 µs = 4.3 ms per second".
Its own row `:122` measured 11.74 µs with five ACTIVE, so the measured worst is 405 x 11.74 =
4.75 ms per second, and several ACTIVE plus finished signals together was never measured
(`_active_signals` is never pruned, `:126`). My two runs of the same bench on the green export gave
9.22 and 11.39 µs with five ACTIVE, which is 3.7 and 4.6 ms per second at 405 prints (G8).
Extrapolating the plan's rows linearly, five ACTIVE plus 100 finished is about 20 µs, about 8 ms per
second, under 1% of a core (analytic, not measured).

**Failure scenario:** none in code. The decision not to gate stands on any of these numbers, and a
new-extreme gate would save about a third (`:123`). The defect is a reason for not doing work stated
as a bound it is not, which is the class AGENTS.md holds to the same evidence bar as a fix.

**Fix:** "at the measured worst row, 405 x 11.74 µs = 4.8 ms per second, under 0.5% of a core; five
ACTIVE plus finished signals was not measured, and extrapolates to under 1%", with the
extrapolation labelled mechanism.

### F5 [opus] [informational] The prefactor preserves behaviour on every live path, but not strictly

Three differences between `5ab953a5` and its base, none reachable from the live caller:
1. The numeric check now runs before the throttle (`orchestrator.py:4143-4151`), so a non-numeric
   price no longer takes the second's slot. Unreachable: `TradeEvent.price` is a float
   (`core/types.py:142`), and the feed drops non-positive prices (`nats_feed.py:1263-1264`).
2. The slot is taken before the loop, where base `main.py` took it after the awaited call. Only a
   RuntimeError from `_active_signals` changing size during an awaited persist can escape the
   per-signal `try`, because the iterator raises outside it (`:4156`); mechanism, not reproduced.
   In base, the next print of that second would retry. At the prefactor, the rest of that second was
   not checked at all. After green, levels are checked on every print anyway and only one path
   sample is lost.
3. A `None` timestamp: base raised AttributeError at the call site; the prefactor and green
   evaluate every such call and sample at `now`. Unreachable: `TradeEvent.exchange_timestamp` is a
   datetime (`core/types.py:141`), and `nats_feed.py:1255-1258` falls back to now.

The prefactor changed no test (G3), so its resilience reading holds: it forced no test edit.

### X2 [opus] [informational] D573 moves the outcome series at its deploy

3 of 125 post-sprint outcomes differ between the throttle and every-print checking (plan
`:114-116`). NQ 553 (a recorded T3 winner that is a stop-out) and GC 580 (T1 then STOP that is a
plain STOP) read better under the throttle than they were; ES 426 (STOP that is T1 then STOP) read
worse. The anti-goals rightly keep the stored outcomes as recorded. The weekly signal review (D506)
compares weeks, so outcomes on either side of the D573 deploy come from two different trackers.

**Fix:** one line in the D573 row naming the deploy as a boundary for the weekly review.

## Refuted

### F2 [opus] Double-publish or reordering regression: REFUTED

Hypothesis: checking every print lets two `SignalUpdated` events publish milliseconds apart and
arrive out of order, or publish twice. Refuted as a D573 regression. Before D573, a multi-target
print already published back to back from one call, and first-of-second prints can be milliseconds
apart across a second boundary. `publish_sync` creates one task per event
(`core/event_bus.py:88-98`), and the Telegram sender retries with sleeps (`telegram/bot.py:305-410`),
so cross-event ordering was never guaranteed. Double-publish is excluded: the only caller is
sequential (`main.py:6552-6556`, inside the per-event loop), and the status flip and the `hit` flag
are set before the first `await` (`orchestrator.py:4181`, `:4208`).

### X4 [opus] Loose wording in the mech DECLINE log: REFUTED

Hypothesis: the DECLINE log (`orchestrator.py:2884-2893`) reads as the signal being declined, while
the LLM micro then runs, so the log misdescribes the live route that F1 depends on. Refuted: the
log's subject is the mech candidate, which does decline; the LLM fallback that follows logs its own
warning (`:1399-1406`) before it runs (`:1398-1452`), and the parse plan records the same route
(P12, `:42`). The hypothesis's original wording was lost in a context compaction; this is its
substance.

## Checked, no finding (12)

1. *Stale seeder prints:* the replay seeder calls the indicators directly and never calls
   `check_signal_levels`.
2. *Aberrant prints:* every-print crossing lets any single print trigger a level, where before only
   the first print of each second could. The throttle was never a plausibility filter, since it
   acted on whatever print came first in each second, bad or not; the feed's only price filter drops
   non-positive prices (`nats_feed.py:1263-1264`). I did not inspect the prints behind the 3 changed
   outcomes (plan `:114-116`).
3. *Feed-loop death:* a raise inside `check_signal_levels` is caught per signal
   (`orchestrator.py:4157`, `:4229`), and anything that escapes is caught by the caller's per-event
   `try` (`main.py:6490`, `:6581-6582`).
4. *CPU:* G8; the record's wording is X5.
5. *Stop-first ordering:* L2 killed.
6. *Hit idempotence:* L1 killed.
7. *CLOSED on a full ladder:* L3 killed.
8. *Non-ACTIVE signals are not crossed:* L4 killed.
9. *Throttle-state lifetime:* `_last_print_second` starts as None in `__init__` (from `5ab953a5`)
   and lives as long as the orchestrator; K3 killed (a `>` against None raises on the first call).
10. *The fourth commit:* `31f2ae84` adds only `from __future__ import annotations` and a blank line
    to the test file, restoring what `6799d848` dropped (plan `:55-57`).
11. *Residue of the moved throttle:* none. `check_signal_levels` has one caller in `src` and
    `scripts` (`main.py:6552`), and `last_signal_level_second` appears nowhere.
12. *The sim's denominator:* the 30 level-less episode rows cannot inflate "3 of 125", because the
    sim skips rows without `stop_loss` or `targets` (`tasks/tracker-intra-second-sim.py:65`).

## Disagreements between legs

None. Codex was not run, so there was nothing to adjudicate across models. Inside this leg, the
refutations of F2 and X4 and the narrowing of X1 are the places where a hypothesis lost to the code.

## Open questions

1. The share of production terminals that land off-grid, which is F1's activation rate once paths
   are attached. Analytic only here: at high print rates most crossings are not the first print of
   their second. `tasks/tracker-intra-second-sim.py` could measure it by counting STOP_HIT and CLOSE
   events whose print is not the first of its second.
2. Whether a roll gets committed while a signal is ACTIVE (X1). Operational, not code.
3. Whether, on a startup roll, the listener task finishes before the feed loop starts consuming
   (X1's race). Not measured.
4. Bin 3, one line: 30 rows in `booksmart_data.signals` carry `signal_type` LONG or SHORT but no
   status, stop or targets (G14), so any population query over that table that filters on
   `signal_type` alone mixes two writers.

## What I verified

- **G1, full suite at `31f2ae84`:** `PYTHONPATH=src python -m pytest tests -q -p no:cacheprovider`
  in the worktree gave `8233 passed, 1 skipped, 26 deselected, 242 warnings in 472.48s`, `EXIT=0`.
  The output file opens with `31f2ae848eef904b9e07a6b4432b6924c1acaf58`, so it is the commit under
  review. It matches the CONTRACT's 8,233.
- **G2, red at `6799d848`** (scratch export `red679`, identical to `6799d848` apart from CR): the
  plan's two-file command
  (`tests/ai/test_orchestrator_lifecycle.py tests/signals/test_path_metrics.py`) gave
  `3 failed, 52 passed in 3.54s`. Exactly the three level tests fail, each on an empty publish list;
  the guard passes.
- **G3, prefactor at `5ab953a5`:** `git show --stat` lists `src/booksmart/ai/orchestrator.py` and
  `src/booksmart/main.py` only, 14 insertions and 11 deletions, no path under `tests/`. The lifecycle
  file alone: 26 passed; the two-file command: 51 passed.
- **G4, green at `31f2ae84`** (scratch export `mut31`, whose CRLF `orchestrator.py` hashes to sha1
  `a7445f2f1a902e5f6017361fc764dc6043c2ba3d` and is identical to `31f2ae84` apart from CR): the
  lifecycle file alone: 30 passed; the two-file command: 55 passed.
- **G5, ruff at `31f2ae84`:** `python -m ruff check --no-cache src scripts tests` (ruff 0.15.10) gave
  `All checks passed!`, `EXIT=0`.
- **G6, F1 run** (`f1_demo.py`). LONG, stop 4447, T1 4453, T2 4456; times are seconds after
  2026-09-14T18:00:27.100Z. "Grid" is the base orchestrator at `436f27bb`, called only on the first
  print of each second as base `main.py` did; "every print" is the green export.

  | Scenario | Prints (s, price) | Production (both modes) | Path, grid | Path, every print | Replay against the every-print path |
  |---|---|---|---|---|---|
  | A: zone 4449-4451, off-grid stop while ACTIVE | 0.0 4450.50; 1.0 4449.00; 1.4 4446.90; 2.0 4446.50; 3.0 4448.00 | INVALIDATED, [STOP_HIT] | TERMINAL STOP_HIT, 3 samples, min 4446.5 | ACTIVE, 2 samples, min 4449.0, max 4450.5 | STOP_HIT, `extrema_discrepancy` True (false alarm) |
  | B: zone 4451.50-4452.50, off-grid stop while PENDING | 0.0 4450.00; 1.0 4449.00; 1.3 4446.80; 2.0 4446.60; 3.0 4448.00 | INVALIDATED, [STOP_HIT] | TERMINAL STOP_HIT, 3 samples | PENDING_ENTRY, 2 samples | STOP_HIT, `extrema_discrepancy` False (miss) |
  | C: zone 4449-4451, off-grid close | 0.0 4450.50; 1.0 4453.20; 2.0 4455.00; 2.6 4456.10; 3.0 4457.00 | CLOSED, [TARGET_HIT 0, TARGET_HIT 1] | TERMINAL TARGET_LADDER_COMPLETE, 4 samples, max 4457.0, crosses [T, T] | ACTIVE, 3 samples, max 4455.0, crosses [T, F] | TARGET_LADDER_COMPLETE, `extrema_discrepancy` True (false alarm) |

  Against the grid paths the replay agrees in all three (`extrema_discrepancy` False).
- **G7, review mutants** (`review_mutants.py`, output `review_mutants.out`). Method: each mutant's
  old fragment is asserted to occur exactly once in the green export; bytecode is cleared; a
  subprocess proves the imported module is the mutated file and counts the new fragment; the
  lifecycle file is run (baseline 30 passed); the original bytes are restored in a `finally`; the
  file re-hashes to `a7445f2f...` at the end. The worktree is never written.

  | Mutant | Site | Result | Killed by |
  |---|---|---|---|
  | K1 minute-blind key, `exchange_timestamp.second` | `:4149` | SURVIVED | none |
  | K2 `round()` key | `:4149` | SURVIVED | none |
  | K3 `>` against None | `:4150` | KILLED (4) | all four D573 tests (TypeError on the first call) |
  | K4 monotone `>` | `:4150` | SURVIVED | none; equivalent on in-order input |
  | K5 no-timestamp default False | `:4147` | SURVIVED | none; unreachable live |
  | K7 `sample_ts = now` | `:4155` | SURVIVED | none |
  | L1 hit idempotence off | `:4200` | KILLED (2) | `test_long_duplicate_tick_does_not_republish_hit_target`, `test_target_hit_persists_hit_flag_so_restart_does_not_refire` |
  | L2 no `continue` after STOP_HIT | `:4195` | KILLED (1) | `test_long_stop_hit_invalidates_and_stops_target_checks` |
  | L3 full ladder stays ACTIVE | `:4223` | KILLED (2) | `test_a_fully_hit_ladder_closes_in_the_same_pass`, `test_a_closed_signal_does_not_publish_a_later_stop_hit` |
  | L4 INVALIDATED still crossed | `:4158` | KILLED (2) | `test_long_invalidated_signal_no_longer_checked`, `test_non_active_signal_ignored` |
  | S1 stop on the grid only, both sides | `:4177` | KILLED (2) | both stop tests |
  | S2 targets on the grid only, both sides | `:4197` | KILLED (1) | the LONG target test |
  | S3 SHORT target on the grid only | `:4205` | SURVIVED | none |
  | S4 SHORT stop on the grid only | `:4179` | KILLED (1) | the SHORT stop test |
  | S5 LONG target on the grid only | `:4205` | KILLED (1) | the LONG target test |
  | S6 LONG stop on the grid only | `:4179` | KILLED (1) | the LONG stop test |
  | O1 sampler passed `stop=None` | `:4314` | SURVIVED | none; pre-existing |

  L3's proof reads `loaded=True 2` because its replacement text also occurs at `:1758`; its old
  fragment occurred once. The dispatcher's own matrix (M1 to M6, plan `:59-62`) is complementary:
  it varies the sampler gate, while these vary the grid key and the level branches.
- **G8, cost per call** (`bench_levels.py` on the green export: legacy construction mode, so no
  path sampler; 200,000 calls per row; a print that hits nothing; one repeated timestamp):

  | ACTIVE, finished | Run 1 (µs) | Run 2, final segment (µs) | Plan `:122` (µs) |
  |---|---|---|---|
  | 0, 0 | 1.08 | 1.06 | 0.55 |
  | 1, 0 | 2.98 | 3.20 | 2.13 |
  | 5, 0 | 9.22 | 11.39 | 11.74 |
  | 1, 20 | 3.89 | 4.72 | not run |
  | 1, 100 | 6.28 | 8.67 | 10.62 |

  Run to run it moves by up to 38%. At 405 prints per second, the worst measured row costs 3.7 to
  4.8 ms per second.
- **G9, merge and deploy state** (re-checked in the final segment): `31f2ae84` is on
  `tracker-intra-second` only; main is at `643c5ebc`, 23 commits past the merge base `436f27bb`, and
  0 of them touch the three files, so the branch merges without conflict in them. The running image
  was created 2026-09-14T16:34:44Z, so D573 is not deployed.
- **G10, proposed tests at green** (scratch file `mut31\tests\ai\test_d573_proposed.py`): 5 passed
  alone, 35 passed together with the lifecycle file. Mutation (`proposed_kill2.out`): K1 killed by
  the grid-key test and the strengthened guard; K2 and K7 killed by the samples test and the
  strengthened guard; S3 killed by the SHORT test; O1 killed by the grid-stop test; K4 and K5
  survive; bytes restored, sha matched.
- **G11, population** (`booksmart_data.signals`, the 14 days to 2026-09-19, read by `psql` in the
  timescaledb container; first-row times as `psql` printed them):

  | Instrument | Rows | First row | CLOSED | INVALIDATED | No status | With `placement_path` |
  |---|---|---|---|---|---|---|
  | ESU6:CME | 36 | 2026-09-08 13:10 | 1 | 14 | 21 | 0 |
  | GCZ6:COMEX | 31 | 2026-09-09 14:10 | 4 | 20 | 7 | 0 |
  | NQU6:CME | 35 | 2026-09-08 05:10 | 5 | 28 | 2 | 0 |
  | Total | 102 | | 10 | 62 | 30 | 0 |

  0 ACTIVE, which matches plan row `:125`.
- **G12, live switches** (read with `docker inspect` through a redaction: names and non-secret flags
  only). GC: `RITHMIC_CONTRACT_OVERRIDE` set and `ROLL_GATE_ENABLED` true, so the gate returns at
  `roll_gate.py:134`. ES and NQ: `ROLL_GATE_ENABLED` false, no override. All three:
  `AI_BRIEF_MODE=mech`, `AI_MECH_CANDIDATE_ENABLED=true`, `AI_MECH_DIMENSIONS_ENABLED=true`. The
  profiles run construction in shadow (`config/profiles/gc.yaml:23`, `es-draft.yaml:26`,
  `nq-draft.yaml:26`), so the path observer is active. Product containers created 2026-09-14,
  started 2026-09-19T05:08:48Z.
- **G13, proposed tests at red** (the same scratch file in `red679`): 1 failed, 4 passed, `EXIT=1`.
  The only failure is the SHORT target test, on an empty publish list ("Right contains one more
  item: ('TARGET_HIT', 0)"). So the strengthened guard and the O1 test pin behaviour that existed
  before green, which is what a guard at the red commit must do.
- **G14, producers.** Every row with an `ai_provider` is `mech`: ES 15, GC 24, NQ 33, 72 in total.
  The 30 rows with no `ai_provider` and no `status` (ES 8 LONG and 13 SHORT, GC 3 LONG and 4 SHORT,
  NQ 2 SHORT) have one of two key sets: 13 rows from 2026-09-14 19:55 to 2026-09-18 14:15 with
  `bias_reasoning, confidence, confirming_at, confirming_side, conviction, conviction_threshold,
  episode_emission, episode_type, id, instrument, level_price, signal_type, timestamp, trigger`, and
  17 rows from 2026-09-08 15:48 to 2026-09-14 15:49 with the same keys less `confirming_side`. They
  come from an episode-emission writer, not `generate_signal`, carry no stop or targets, and are
  never crossed (`:4158`). None carries a path. So no LLM-micro directional signal was emitted in
  those 14 days; the route is still reachable in code.
- **G15, F3's exact replacement text** (`guard_final.py`, output `guard_final.out`): built into a
  copy of the lifecycle file in both exports (CRLF preserved), then run. ruff `--no-cache` on the
  copy: `All checks passed!`. Green: 30 passed. Red: 3 failed, 27 passed, the failures being exactly
  the three level tests. Grid-key mutants against the guard alone (`-k`): K1, K2 and K7 KILLED; K4
  and K5 SURVIVED. Orchestrator bytes restored (sha1 matched), both copies removed.

## Could not check

- M5: the feed loop has no test, so restoring a throttle in `main.py` survives the suite. The plan
  records this (`:141-142`).
- K4 under out-of-order arrival: no test feeds prints out of order.
- The prints behind the 3 changed outcomes (checked item 2).
- X1's startup race, and the CME halt hours, which come from the exchange's published schedule
  rather than from a measurement here.
- The Codex leg: not run (no access).

## Dispatcher notes

1. `.gitignore:225` (`!docs/*-review.md`) already un-ignores this report (`git status --short` shows
   `??`), so the plan's step at `:68-69` is unnecessary. Commit this file path-scoped.
2. F3 and F4 are the only source or test edits. Batch them into one Muse brief (plan `:70`). F3's
   replacement text and F4's comment are quoted verbatim above, and F3's was run (G15).
3. F1's records and X2, X3 and X5 are edits to the plan's Premises table and prose, which sit below
   the frozen CONTRACT block, and to the D573 row. None touches the CONTRACT, so none needs an
   AMENDED line.
4. X1 belongs to the freeze plan as a phase C item with its trigger; it is not this plan's work.
5. The worktree holds three untracked files from a peer session (`tasks/fetch_body_images.py`,
   `tasks/fetch_es_daily_plans.py`, `tasks/sitemap.xml`), left alone here. `git worktree remove`
   refuses a worktree with untracked files; do not pass `--force` without checking with that
   session.
6. This was round 1 of at most two.

## Scratch artefacts

In the session scratchpad,
`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\4fbd4f82-cb0f-4f3f-a780-68b0869d859a\scratchpad\`,
which dies with the session. Everything load-bearing from them is transcribed above.
- Exports: `mut31` (the green tree), `red679` (the red tree), `base436` (the base tree), `pre5ab`
  (the prefactor tree).
- Scripts: `f1_demo.py`, `review_mutants.py`, `proposed_kill.py`, `bench_levels.py`,
  `guard_final.py`, and `mut31\tests\ai\test_d573_proposed.py`.
- Outputs: `f1_demo_every.out`, `f1_demo_grid.out`, `review_mutants.out`, `mutant_runs\*.txt`,
  `proposed_kill.out`, `proposed_kill2.out`, `guard_final.out`, `full_suite_31.txt`.

## Corrections to earlier checkpoints of this file

1. G3 and G4 gave 51 and 55 as the lifecycle file's counts. Those are the two-file command's
   counts; the lifecycle file alone is 26 at the prefactor and 30 at green.
2. TOOLS said the production read was denied after one attempt and not retried. It was retried,
   because a refusal here is a retryable event: 5 attempts, 1 refused, 4 permitted.
3. F1 said the population could not be re-measured and leaned on 12-day-old second-hand evidence.
   It is now measured (G11, G14).
4. F3 proposed three extra assertions, a SHORT test and an optional 60 s case. The fix is now one
   replacement guard body, run and mutation-tested (G15), and the SHORT and O1 tests moved outside
   the contract because they change the test count.
5. The CPU line took the plan's 10.62 µs as the worst case; see X5.
6. The aberrant-prints line called the 3 changed outcomes "all genuine touches (plan `:115-116`)".
   Those rows give times and sequences, not a plausibility check, and I did not inspect the prints;
   the line is replaced by checked item 2.
7. F4's fix text changed, and `path_metrics.py:215` joined the record-only list.
