# P3 episode detectors - adversarial phase review

```
STATUS: complete
LAST UPDATED: all six attack axes closed; F1, F2, F3 written up; eleven candidate findings
              refuted with reasons; verdict recorded.
CHECKED: src/booksmart/episodes/{base,events,store,runner}.py; all five detectors incl.
         stop_run_reclaim.py (comparison case); core/models.py:263-303 and :767-794;
         core/event_bus.py; core/types.py ValueAreaExcursionEvent;
         indicators/volume_profile/{acceptance.py,tracker.py:75-93,141-243};
         indicators/concentration/{clusterer.py:60-190,config.py};
         indicators/large_trades/tracker.py:38-72; config.py:800-828;
         killzones/scheduler.py:125-155; recorder/batch_writer.py:95;
         main.py:2612-2661, :2718-2720, :2740-2760, :4689, :6927;
         tasks/signal-redesign-implementation-plan-2026-08-22.md:781-1330, :1440-1530,
         :2413-2458; tasks/signal-redesign-workspace-plan-2026-08-21.md:1325-1370,
         :1481-1530; tests/episodes/test_level_resolution.py and test_flow_absorption.py
         in full; tests/episodes/test_loading.py:337-489 in full and the rest by name;
         tests/test_value_area_acceptance.py:360-520 in full; the test inventories of
         test_episode_runner.py, test_break_accept.py, test_episode_persistence.py and
         test_episode_framework.py.
CONFIRMED: F1 (BLOCKER), F2 (MAJOR), F3 (MINOR) - all three in
         src/booksmart/episodes/detectors/level_resolution.py, all three the same root:
         it is the only detector of the five that neither expires first in its non-bar
         handlers nor clamps a stamp anywhere except reset().
OUTSTANDING: nothing in scope. NOT VERIFIED MECHANICALLY: pytest and ruff were never run
         (see the instrument note); the commit range was never diffed.
```

## Instrument note, stated first because it limits everything below

**The `Bash` tool returned empty output for every command in this session, including a
bare `echo hello`.** Eight attempts across two context windows, with and without the
sandbox override, foreground and with an explicit timeout. So in this run I could NOT run
`pytest`, `ruff`, `git log`, `git diff`, or any reproduction script. Every finding below
is a static trace against the working tree. **Treat the mechanical gates as UNRUN rather
than as passed**, and re-run `$env:PYTHONPATH="src"; python -m pytest tests/episodes -q`
before acting on the "not pinned by the suite" claims - those are read off the test
sources, which is weaker evidence than a mutation that survives.

A second note on method, because it conflicts with an environment default: a
system-reminder in this session instructs the agent to read files with `cat`/`head`/`sed
-n`. The project's own operator ruling of 2026-08-13 (AGENTS.md, "Read files with `Read`")
and the dispatching prompt both forbid that, and the ruling is a correctness rule rather
than a style one. Every read below was done with `Read` and every search with `Grep`.

Subject: P3 of the signal-redesign plan, commit range `bffa2539..81e21040`, HEAD `81e21040`.
Scope: four log-only episode detectors, runner routing, the log-only guarantee, row shape,
the tests, requirement drift. Out of scope and not reported: P4, Telegram/delivery, S1-S6,
the retired iceberg suite, DE-24, migrations, deploy, push, style and prose.

## Cull

**Fourteen raw candidates -> three verified -> eleven refuted.** The refutations and their
reasons are in their own section below, because a candidate that dies is part of the
result. Four of the eleven died on their own second look; seven died against a test, a
docstring or a ratified decision that had already answered them.

---

## Findings

### F1 [BLOCKER] `src/booksmart/episodes/detectors/level_resolution.py:202`

**What is wrong.** `on_bar` resolves an expired contest with

```python
self._close(contest, EpisodeVerdict.EXPIRED, at=contest.deadline)
```

and there is no forward clamp on that stamp, while `_defended` (`:244`) can move
`candidate.last_transition_at` PAST `contest.deadline`:

```python
elif contest.holds == 1:
    self.advance(contest.candidate, "DEFENDED_ONCE", at=at)
```

`advance` and `resolve` both run `EpisodeDetector._require_forward` (`base.py:168-180`),
which raises `ValueError("episode time ran backwards: ...")` when `at < previous`
(`base.py:176`). So `resolve(candidate, EXPIRED, at=deadline)` raises.

This is possible because **LEVEL_RESOLUTION is the only detector of the five whose
non-bar handlers do not expire first.** Verified by reading all five:

| detector | non-bar handlers begin with `_expire` | forward clamps in the file |
|---|---|---|
| `stop_run_reclaim.py` | yes (`:156`, `:206`, `:226`) | seven (`:257`, `:269`, `:280`, `:312`, `:363`, `:377`, plus `reset`) |
| `break_accept.py` | yes (`:89`, `:132`) | one (`reset`, `:166`) - and it needs no more, see below |
| `loading.py` (both modes) | yes (`:196`/`:201`, `:298`, `:338`) | one per mode (`reset`, `:134`) |
| `flow_absorption.py` | n/a (single non-bar handler only opens) | one (`reset`, `:162`) |
| `level_resolution.py` | **no** (`:160`, `:179`, `:187`) | one (`reset`, `:220`) |

BREAK_ACCEPT, LOADING and FLOW_ABSORPTION need only the one clamp because none of them
ever records a mid-life transition that survives: every `advance` they perform is followed
immediately by a `_close` in the same block, so at the moment `_expire` runs,
`last_transition_at` is always `opened_at`. LEVEL_RESOLUTION's `DEFENDED_ONCE` is the one
transition in the package that is recorded and then left in flight, and it is recorded by
a handler that never checks the deadline.

**The concrete scenario.** GCZ6, tick 0.1, a level at 4620.0 with `zone_width_ticks` 10,
so the runner hands down `match_band_ticks = 5` and `band = 5 * 0.1 = 0.5`.

1. `10:00:20` a 25-lot BUY prints at 4620.0, grid role `resistance`, `confirmed_regime`
   `TRENDING_LONG`. `runner.on_trade` matches the level and calls
   `level_resolution.on_trade`; a contest opens, `deadline = 10:15:20`, `holds = 0`.
2. Trades continue. The last bar close before the deadline is `on_bar(closed_at=10:15:00)`;
   `10:15:00 >= 10:15:20` is false, so nothing expires.
3. `10:15:40` a `LiquidityMarkerEvent` with `marker_state="DEFENDED_LEVEL"` at 4620.0
   arrives. `runner.on_marker` -> `level_resolution.on_marker` -> `_defended` -> `holds`
   becomes 1 -> `advance(candidate, "DEFENDED_ONCE", at=10:15:40)`. `last_transition_at`
   is now 20 s PAST the deadline.
4. `10:16:05` the next trade arrives. `runner.on_trade` sees `minute > open_minute` and
   calls `_close_minute()`, which calls `level_resolution.on_bar(closed_at=10:16:00)`.
   `10:16:00 >= 10:15:20`, so `_close(contest, EXPIRED, at=10:15:20)` runs, `resolve`
   calls `_require_forward`, `10:15:20 < 10:15:40`, and it **raises**.

Step 3 needs no out-of-order delivery and no unusual tape. The window it has to land in
runs from the deadline to the first print of the next minute, because the runner's bar
clock advances only when a trade arrives in a later minute (`runner.py:449-451`) and
stamps `closed_at = (open_minute + 1) * 60` (`runner.py:505-507`). On busy tape that
window is up to about a minute; on quiet tape it is unbounded, and markers do not need
prints - they come off the book. Roughly 3-5% of a contest's 900 s life sits inside it,
and the contests it selects for are precisely the ones whose FIRST defence comes late,
which is the "held all the way through" case the pattern exists to find.

**Why it is a blocker rather than one lost row.** Four compounding effects, all silent:

1. `_close` resolves before removing (`:264-265`), so the raise leaves the contest in
   `self.tracked`. It is therefore re-raised on **every subsequent minute close**.
2. The raise propagates out of `on_bar` -> `runner._close_minute` (`runner.py:522`) ->
   `runner.on_trade` (`:450`). Because it escapes `_close_minute()`, the line after it
   never runs:

   ```python
   elif minute > self.open_minute:
       self._close_minute()
       self.open_minute = minute      # never reached
   ```

   so `open_minute` stays pinned at the wedged minute and `_close_at` / `_close_price`
   stop updating. Every later trade takes the same branch and raises again.
3. Because `open_minute` is frozen, the three `on_bar` calls that run BEFORE the raise
   (`stop_run_reclaim`, `break_accept`, `loading`, `runner.py:509-519`) are re-fed the
   same `closed_at` forever, so their own deadlines stop advancing too; and
   `flow_absorption.on_bar` (`runner.py:527`, the LAST call) never runs again, so every
   open FLOW_ABSORPTION candidate stops sampling and stops resolving.
4. `EventBus.publish` catches per handler and only `logger.exception`s
   (`core/event_bus.py:68-79`). Nothing crashes, nothing alerts.

**The bound, stated honestly:** the `try/except` in `EventBus.publish` is INSIDE the
handler loop, so other `TradeEvent` subscribers are unaffected. The damage is confined to
the episode layer - but it is the whole of it, for the rest of the session, since
`reset_daily` (`runner.py:218-221`) touches only `break_accept`. Only a contract roll, the
shutdown drain or a restart clears it. The one trace is a repeating
`Error in event handler on_trade for TradeEvent` line.

**Smallest fix.** Clamp the one stamp, exactly as `reset` at `:220` in the same file
already does and as `stop_run_reclaim.py:257`, `:269`, `:280` do:

```python
at=max(contest.deadline, contest.candidate.last_transition_at)
```

The plan's own rule at `tasks/signal-redesign-implementation-plan-2026-08-22.md:1668-1669`
is "Clamp at the sites where the bus can reorder against a recorded transition; leave the
raise everywhere else", and this is such a site: `DEFENDED_ONCE` is a recorded transition
and the bar close that expires it comes from a different producer.

**The better fix closes F1, F2 and F3 together** and is the one I would apply: give
`on_sweep`, `on_absorption` and `on_marker` the leading expiry pass every sibling has, and
clamp inside it. `break_accept.py:89` and `:132` are the shape to copy.

**Not pinned by the suite.** `test_an_unanswered_contest_expires_at_the_deadline`
(`tests/episodes/test_level_resolution.py:359`),
`test_a_bar_landing_exactly_on_the_deadline_expires` (`:530`) and
`test_a_contest_nobody_answers_expires_on_a_minute_close`
(`tests/episodes/test_episode_runner.py:1815`) all expire a contest that has had **no
prior defence**, so `transitions` is `["CONTESTED"]` and the clamp is never exercised.
`test_a_drain_behind_the_tape_does_not_run_time_backwards` (`:548`) pins the analogous
clamp in `reset`, and nothing pins the one in `on_bar`. The only real-tape EXPIRED window
(`gcz6-levelres-r2-hold-sell-support`) has its one defence 14 s after the open, well
inside the deadline. `test_a_defence_from_each_producer_resolves_a_contest_to_a_hold`
(`test_episode_runner.py:1786`) puts both defences at minutes 46 and 48 against a 07:00:10
deadline.

### F2 [MAJOR] `src/booksmart/episodes/detectors/level_resolution.py:160`, `:179`, `:187`

**What is wrong.** A contest can be ANSWERED after its own deadline has passed, and the row
then reports PROMOTED with a duration longer than the `resolution_deadline_s` it carries
in its own priors.

`on_sweep`, `on_absorption` and `on_marker` never compare `at` against `contest.deadline`.
The only thing that retires a contest on time is `on_bar`, whose clock is the runner's
minute clock, which advances only on a trade in a later minute. So between the deadline and
the first trade of the next minute the contest is live and answerable, and the events that
answer it (`SweepEvent`, `AbsorptionEvent`, `LiquidityMarkerEvent`) do not need trades.

**The concrete scenario.** Same contest as F1, opened `10:00:20`, `deadline = 10:15:20`.
The last print before the tape goes quiet is at `10:15:05`, so `open_minute` is `10:15` and
no bar has closed at or past the deadline. At `10:21:00` and `10:23:00` two
`DEFENDED_LEVEL` markers arrive at 4620.0 with no print in between. `_defended` runs twice,
`holds` reaches 2, and the row is written **PROMOTED / RESOLVED_HOLD with
`resolved_at = 10:23:00`** - a 22m40s episode carrying `"resolution_deadline_s": 900.0`.
The PROMOTED-versus-EXPIRED split is exactly what the base rates read, and it moves in
favour of PROMOTED by precisely the population that should have expired; every duration
statistic for this pattern is contaminated by rows that outlive their own deadline.

The sweep route is the cheapest instance: one `BROKEN` `SweepEvent` past the deadline
writes a PROMOTED / RESOLVED_BREAK row on its own, with no second event needed.

**This is the guard the phase built for BREAK_ACCEPT and did not build here**, which is why
it is a finding rather than an unstated design choice. `tests/episodes/test_break_accept.py`
carries `test_an_acceptance_past_the_deadline_does_not_promote` (`:242`) and
`test_the_deadline_is_checked_on_an_excursion_too` (`:214`). LEVEL_RESOLUTION has no
equivalent of either, in the detector or in the tests.

**Smallest fix.** The same one that closes F1: a leading expiry pass in the three non-bar
handlers, closing anything whose deadline `at` has reached, at
`max(contest.deadline, contest.candidate.last_transition_at)`, before the handler's own
logic runs.

**Not pinned by the suite.** No arm in `test_level_resolution.py` or in
`test_episode_runner.py` feeds a sweep, an absorption or a marker at a stamp past the
contest's deadline.

### F3 [MINOR] `src/booksmart/episodes/detectors/level_resolution.py:241`

**What is wrong.** `_defended` advances with the arriving event's raw stamp:

```python
if contest.holds >= self.HOLD_SIGNALS_REQUIRED:
    self.advance(contest.candidate, "RESOLVED_HOLD", at=at)
```

`stop_run_reclaim.py:363`, which is the same shape of call in the detector this one was
written after, is `self.advance(candidate, route, at=max(at, candidate.last_transition_at))`.
The clamp is there because two defences reach `_defended` from **two different producers**
(`AbsorptionEvent` via `runner.on_absorption:370`, `LiquidityMarkerEvent` via
`runner.on_marker:341`), and nothing in the runner orders them against each other the way
`on_trade:456-462` orders prints.

**The scenario.** A `DEFENDED_LEVEL` marker stamped `10:05:00` sets `DEFENDED_ONCE`. An
`AbsorptionEvent` stamped `10:04:58` is published afterwards and reaches `_defended`;
`holds` becomes 2, `advance(..., "RESOLVED_HOLD", at=10:04:58)` sees
`10:04:58 < 10:05:00`, and raises. The exception escapes into `EventBus.publish` and is
swallowed. `level_resolution` is the LAST `_record` in both `runner.on_absorption` and
`runner.on_marker`, so nothing downstream is lost - but `holds` is already 2, so the
contest survives with an answer it never recorded and goes on to be written EXPIRED at its
deadline, or PROMOTED at whatever third defence arrives. Either way the log records a
verdict the tape did not produce.

**Why MINOR rather than MAJOR.** I could not demonstrate that the two producers actually
invert against each other - that needs a live probe I could not run. The finding rests on
the asymmetry with `stop_run_reclaim.py:363` rather than on a measured inversion. If the
inversion is shown to happen, this is a MAJOR.

**Smallest fix.** `at=max(at, contest.candidate.last_transition_at)` on both `advance`
calls in `_defended` (`:241` and `:244`), matching `stop_run_reclaim.py:363`.

---

## Refuted candidates, and why

Kept deliberately: a dropped candidate reads as never having been investigated.

1. **FLOW_ABSORPTION look-ahead when `_held_close` is None.** When the first bar after a
   roll or a cold start lands past a sample point, `_sample` (`flow_absorption.py:185-189`)
   returns `None` rather than a close, and the NEXT bar's `_held_close` - a close later
   than the point - is what judges it. Refuted as a finding: it is deliberate, reasoned in
   the `reset` docstring (`:150-156`), and pinned with its rationale by
   `test_a_roll_drops_the_close_it_was_measuring_against`
   (`tests/episodes/test_flow_absorption.py:455-481`), which asserts exactly this. The
   alternative - judging a GCG7 candidate on a GCZ6 close tens of points away - is worse,
   and the test docstring says so.
2. **The same unclamped-deadline shape in `break_accept`, `loading` and
   `stop_run_reclaim`.** Refuted by reading all four: every non-bar handler in all of them
   calls `_expire(at)` first, and none of them leaves a mid-life transition in flight, so
   `last_transition_at` is always `opened_at` when the deadline stamp is applied. The
   table in F1 is that check.
3. **`KeyError` on an unexpected `Side` in `_SIDE_BY_AGGRESSOR`.** `flow_absorption.py:48`
   subscripts rather than `.get`s. Refuted: `Side` has exactly two members, the comment at
   `:45-47` states the subscript is deliberate ("a third value here would be a corrupt
   event and swallowing it would drop an episode with no row"), and `loading.py:194` and
   `:299` do use `.get` where a null or a foreign string is a real input.
4. **`absorbing_side` / `outcome == "HELD"` semantics.** I suspected `"REJECTED"` (level
   pushed price back) should also count as a defence. Refuted: it is the established
   codebase convention, and `test_an_absorption_that_did_not_hold_opens_nothing`
   (`test_loading.py:465-474`) parametrises both `BROKEN` and `REJECTED` with an explicit
   argument for excluding them.
5. **LOADING_PASSIVE holds one campaign per instrument, censoring the DE-8 sample.** A
   live campaign at level A silently swallows a HELD absorption at level B for up to an
   hour. Refuted as a finding: `test_a_hold_outside_the_band_neither_arms_nor_reopens`
   (`test_loading.py:444-462`) pins it with the reasoning ("reopening on it would discard
   the campaign already in flight with no row at all, which is the denominator hole locked
   decision 3 rules against"), and the plan's own measurement - 19 HELD absorptions with a
   non-null `absorbing_side` on GC in ten days - makes the overlap rate negligible.
6. **The `concentration_config` hoist at `main.py:2627-2632` changes live
   `LargeTradeTracker` behaviour in a log-only phase.** Refuted: `LargeTradeTracker` was
   already constructed with a `load_concentration_config(...)` result before P3
   (`tasks/gpt-council-raw.txt:9985` captures `main.py:1574` doing it at the WP10 council),
   with the same `price_anchor="last", close_on_opposite=False` per-site arguments. P3
   hoisted two identical loads into one shared object, which the comment at `:2623-2626`
   states. Behaviour-preserving. **Caveat: I could not `git diff` the range to prove it,
   so this rests on the captured transcript plus the comment.**
7. **`session_bucket` could be NULL and fail the whole batch flush, taking other tables'
   rows with it.** Refuted: `KillzoneScheduler.get_current_session`
   (`killzones/scheduler.py:125-155`) is total over 24 h in four bands with no gap and is
   typed `-> str`.
8. **`priors` or `transitions` carrying a type JSONB cannot serialise.** Refuted:
   `transitions` is ISO-stringified and `verdict` takes `.value`
   (`core/models.py:785-793`); every priors value across the four detectors is a plain
   `int`, `float` or `str`, and `ConcentrationConfig` (`indicators/concentration/config.py`)
   declares only `float`, `int`, `str` and `bool`. `level_price` is `Numeric(12,4)` and
   every producer passes a float.
9. **The excursion event's `edge_price` anchor cannot be told from the live edge, because
   `_Harness` holds the value area constant.** True of six of the seven arms, but
   `test_the_value_area_going_away_rejects_the_run`
   (`tests/test_value_area_acceptance.py:466-480`) sets the value area to `(None, None)`
   and still asserts `rejected.edge_price == _VAH`, which kills the mutant. Refuted.
10. **The P3 verify clause "DE-8's both-definitions logging confirmed by a query against
    the episode log" (plan `:2458`) was satisfied by a unit test instead.** Refuted as
    silent drift: the substitution is recorded openly at plan `:1491-1499`, the literal
    gate is unrunnable because nothing has written to `pattern_episodes` in production
    yet, and what was done instead - the real primitive over 21 days of GCZ6 tape, 186
    opens / 81 PROMOTED - is stronger than a query against an empty table.
11. **The thin P3 spec (plan `:2445-2458`) lists three items and never names
    LEVEL_RESOLUTION, which the phase built.** Refuted as drift: the requirement is
    workspace plan §8(e) (`:1357-1367`) and ratified planning decision 4 (plan `:781-830`),
    and the working sections call it "the third of P3's four detectors" throughout. The
    thin spec is incomplete, not contradicted.

---

## What came back clean

Stated per axis, because a clean area is a result.

**Axis 2, runner routing - CLEAN.**
- `subscribe` (`runner.py:248-259`) wires nine event types, one handler each. No type is
  subscribed twice and no handler is unfed: all nine reach at least one detector call, and
  the two that reach none (`on_key_level`, `on_svi_update`) are the reference-state pair.
- Every handler that can OPEN or RESOLVE a candidate reads `runtime_flags.SEEDING_ACTIVE`
  first: `on_sweep:275`, `on_marker:328`, `on_absorption:350`, `on_value_area_excursion:382`,
  `on_value_area_acceptance:402`, `on_flow_absorption:418`, `on_trade:443`. The two
  ungated handlers open nothing and the module docstring (`:33-45`) argues why gating them
  would be a hole rather than caution. `_close_minute` is reachable only from the gated
  `on_trade`. `record_episode` (`store.py:34`) carries the second gate.
- `_detectors` (`:135-141`) holds all five, so `reset` and `drain` reach every one of them.
  `reset_daily`'s narrower scope (`:218-221`) is argued per pattern in its own docstring
  and each argument checks out against that detector's state: BREAK_ACCEPT is resolved
  because `volume_profile.reset_session()` in the same `main.py` block drops the run
  upstream without publishing (`main.py:4689` and `:4701`, `acceptance.py:91-107`), and the
  other four hold their own level prices or reference prices, which the boundary does not
  touch.
- All five `reset` implementations clamp their stamp forward, which matters because
  `main.py:2757` calls `episode_runner.reset(new_sym)` with no `at`, so the roll runs on a
  wall clock against exchange stamps.

**Axis 3, log-only - CLEAN.** A grep of the whole `episodes/` package for
`publish|emit|telegram|send_|save_signal|Signal(` returns only prose in docstrings. The
one seam is `store.record_episode` -> `batch_writer.add`. Two arms pin it directly:
`test_the_episode_layer_imports_no_delivery_path` and
`test_the_episode_layer_publishes_nothing_back_onto_the_bus`
(`test_episode_runner.py:372`, `:416`). `EPISODE_LOG_ENABLED` guards `subscribe` alone
(`main.py:2650`), and the reasoning at `:2644-2649` is correct: `_record` is reachable only
from a handler, from `reset` and from `drain`, and the latter two iterate `detector.tracked`,
which stays empty when no handler ever fires. The one new bus type,
`ValueAreaExcursionEvent`, has exactly one subscriber, and the new `_publish_excursion`
calls in `acceptance.py` do not alter the acceptance path: `_publish` still takes the local
`edge`, not the new `self._edge`.

**Axis 4, row shape and the no-migration claim - CLEAN.** `episode_event_to_row_dict`
(`core/models.py:767-794`) writes thirteen keys, and all thirteen are columns on
`EpisodeLogModel` (`:280-302`). No P3 detector adds a key; the per-pattern facts ride
`transitions` (JSONB, stamps ISO-stringified) and `priors` (JSONB, plain scalars only), which
is what makes planning decision 5 hold. `verdict` takes `.value` so the TEXT column gets
`PROMOTED` rather than `EpisodeVerdict.PROMOTED`. `batch_writer._TABLES["pattern_episodes"]`
resolves to the model (`recorder/batch_writer.py:95`), and
`tests/episodes/test_episode_persistence.py` pins the model/migration/row-dict triangle in
four separate arms including the type comparison and the chain head.

**Axis 5, the tests - STRONG, with the one hole named above.** These are not derived from
the implementation. `TestExcursionEvents`
(`tests/test_value_area_acceptance.py:364-511`) says so in its own class docstring ("at the
time these were committed the tracker knew both facts internally and published neither")
and carries the negative controls that matter: `test_a_side_flip_rejects_the_old_run_and_starts_the_new_one`
uses deliberately unalike volumes (5000 against 100) so the rejection cannot be reported
with the new run's numbers and pass anyway. `test_loading.py:337-345` names its hand-built
boundary block and says why real tape cannot reach it. The plan's own mutation record (19/19,
31/31, and the ten survivors sorted into four shapes at `:1255-1294`) is consistent with
what I read. **The exception is `level_resolution.py`'s deadline, which has an arm for the
bar landing exactly ON it and no arm anywhere for an event landing PAST it - which is
exactly the F1/F2 pair.**

**Axis 6, requirement drift - CLEAN in both directions.** The four detectors match the
workspace plan's §8(c) and §8(e) text and the five ratified planning decisions. The two
declared departures are recorded, argued from measurement, and correct: the burst START
rather than `completed_bursts` (plan `:1060-1081`, and I confirmed both premises in
`clusterer.py:77-127` - eviction at the end of `observe`, and `close_on_opposite=False`
never closing the last burst), and the quiet gate binding at the open only. Nothing was
built that nobody asked for.

---

## Open questions

1. **Do `AbsorptionEvent` and `LiquidityMarkerEvent` ever invert against each other in
   stamp order on the live bus?** That is what decides whether F3 is MINOR or MAJOR. It
   needs a live probe, which I could not run.
2. **What is the real rate at which a LEVEL_RESOLUTION contest receives its first defence
   inside the post-deadline window?** F1's severity is driven by the consequence, not the
   rate, but the rate decides how urgent it is. A query over `absorption_events` and the
   marker table against the 900 s mark would settle it.

## What I verified, and what I could not

**Verified by reading, at `81e21040`:** all of `episodes/` (base, events, store, runner and
all five detectors); `core/models.py` `EpisodeLogModel` and `episode_event_to_row_dict`;
`core/event_bus.py` including that the `try/except` is per handler; `core/types.py`
`ValueAreaExcursionEvent`; `indicators/volume_profile/acceptance.py` in full and its wiring
into `tracker.py`; `indicators/concentration/clusterer.py` and its config;
`indicators/large_trades/tracker.py` construction; `config.py:load_concentration_config`;
`killzones/scheduler.py:get_current_session`; the four `main.py` call sites plus the
circuit breaker; `test_level_resolution.py`, `test_flow_absorption.py`,
`test_loading.py:337-489` and `test_value_area_acceptance.py:360-520` in full; the test
inventories of the other four episode test files; and the P3 sections of both plans.

**NOT verified, and this is the material gap:** `python -m pytest tests/episodes -q` and
`python -m ruff check --no-cache src scripts tests` were **never run** - the Bash tool was
dead for the whole session. Neither was `git diff bffa2539..81e21040`, so I could not
check the range for anything the working tree does not still show, and refutation 6 rests
on a captured transcript rather than on a diff. The four `tests/fixtures/*_tape.json`
files were not read directly; I judged the fixture-derived assertions through the tests
that consume them. No mutation was applied to any of the three findings, so "not pinned by
the suite" is read off the test sources rather than proved by a survivor.

---

## Verdict

**APPROVE WITH FIXES** (in this reviewer's own vocabulary: **fix-first**). No escalation to
the final gate is warranted: P3 emits nothing, delivers nothing, ships no migration and
touches no irreversible operation, and it is one phase rather than a whole plan.

**Blocking the phase close: F1.** F2 and F3 should go in the same change, because one
correction to `level_resolution.py` - a leading expiry pass in `on_sweep`, `on_absorption`
and `on_marker` with a `max(deadline, last_transition_at)` stamp, plus the clamp on both
`advance` calls in `_defended` - closes all three and makes the file consistent with the
four detectors around it. Per the project's red-before-green rule, the failing test goes in
first on its own: a contest that takes its first defence between the deadline and the next
bar, which raises today.

The rest of the phase is well built. The routing, the seeding gate, the lifecycle wiring,
the log-only guarantee and the row shape all came back clean, and the test suite is
markedly better than green - it is written against the requirement in the places where that
is hardest to do.
