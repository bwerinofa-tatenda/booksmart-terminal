# P2 phase review - episode log

```
STATUS: complete
LAST UPDATED: all eight findings written with citations and probe output; refuted list and
              verification section filled; suite and ruff run; verdict recorded.
CHECKED: plan sections 1-3 and P2; episodes/{__init__,base,events,store,runner}.py;
         episodes/detectors/{__init__,stop_run_reclaim}.py;
         alembic/versions/0040_pattern_episodes.py;
         core/models.py EpisodeLogModel + episode_event_to_row_dict; batch_writer _TABLES entry;
         main.py EpisodeRunner construction + subscribe; core/event_bus.py (exception handling);
         heatmap.py key-level emission + all three reset paths; dynamics.py marker construction;
         backfill/seeder.py both seeding windows; main.py roll handler and daily reset handler;
         killzones/scheduler.py get_current_session; all four tests/episodes/*.py;
         tests/fixtures/stop_run_reclaim_tape.json; scripts/extract_stop_run_fixture.py.
         CLEAN on inspection: the three-layer column agreement (migration/model/row dict),
         the double-resolve guard, list-mutation-while-iterating in all three loops,
         startup seeding suppression, and the minute-boundary stamp itself. See "Refuted".
CONFIRMED: F1 (blocker), F2, F3, F4, F5 (major), F6, F7, F8 (minor).
OUTSTANDING: nothing. Two open questions recorded below are genuinely open, not unverified.
```

**Commit under review:** `09018a00` (`feat(episodes): emit the episode log from live events`), branch `main`.
The scoped files are byte-identical between `09018a00` and the working tree
(`git diff 09018a00 -- <scope>` is empty), so line citations resolve against either.

**Scope:** the P2 episode-log layer only:
`src/booksmart/episodes/{__init__,base,events,store,runner}.py`,
`src/booksmart/episodes/detectors/{__init__,stop_run_reclaim}.py`,
`alembic/versions/0040_pattern_episodes.py`,
`src/booksmart/core/models.py` (`EpisodeLogModel`, `episode_event_to_row_dict` only),
`src/booksmart/recorder/batch_writer.py` (the `pattern_episodes` `_TABLES` entry only),
`src/booksmart/main.py` (the `EpisodeRunner` construction and its subscribe call only),
`scripts/extract_stop_run_fixture.py`, `tests/episodes/*.py`,
`tests/fixtures/stop_run_reclaim_tape.json`.
A second session shares this working tree, so the commit range is interleaved with unrelated work
(axis-r, SVI calibration, signal attempts, options feeds, frontend). That work is out of scope and
is not reviewed here.

**Concurrency note:** this leg was launched blind and concurrent with a Codex `gpt-5.6-sol` xhigh
leg. I have not seen its findings, and I did not wait for them. Overlap between the two reports is
expected and is not evidence either way.

**Cull:** 15 raw suspicions -> 8 verified -> 7 refuted.

---

## Findings

### F1 [BLOCKER] A confirming marker stamped behind the reclaim bar boundary deletes the candidate and writes no row

`src/booksmart/episodes/detectors/stop_run_reclaim.py:228-232` (`_close`),
`:202-214` (`_confirm`), `src/booksmart/episodes/base.py:168-180` (`_require_forward`),
`src/booksmart/core/event_bus.py:74-79` (the swallow).

`_close` removes the candidate from `self.tracked` **before** `self.resolve(...)` runs, and
`resolve` calls `_require_forward`, which raises when the closing stamp precedes the last
transition:

```python
def _close(self, tracked, verdict, *, at):
    self.tracked.remove(tracked)
    return self.resolve(tracked.candidate, verdict, at=at)
```

`_confirm` is the one closing path with no forward guard in front of it. It guards
`at < candidate.opened_at` (`:206`) but not `at <` the RECLAIMED stamp, and the RECLAIMED stamp is
a **synthetic minute boundary** rather than a real event time (`runner.py:181-183`).

Failure scenario, all live and ordinary:

1. Sweep at 10:00:30 opens a candidate; `opened_at = 10:00:30`.
2. The first trade of minute 10:02 arrives, so `EpisodeRunner._close_minute` fires
   `on_bar(closed_at=10:02:00)`. The close is above the level, so the candidate advances to
   RECLAIMED **stamped 10:02:00** and `deadline = 10:07:00`.
3. A `LiquidityMarkerEvent` with `marker_state == "DEFENDED_LEVEL"` and
   `timestamp = 10:01:59.7` is delivered next. Markers are published with the heatmap's
   orderbook frame time (`indicators/liquidity/dynamics.py:501-503`) through `publish_sync`,
   which is `loop.create_task(...)` (`core/event_bus.py:96`), so a marker stamped inside minute
   10:01 routinely runs after a trade stamped 10:02:00 has been handled inline. The two streams
   are independent (`rithmic.mbp` versus `rithmic.trade`) and only the trade stream feeds the
   boundary.
4. `_confirm` matches on side and band, sets `confirmed = True`, sees `deadline is not None`, and
   calls `_close(tracked, PROMOTED, at=10:01:59.7)`.
5. `self.tracked.remove(tracked)` succeeds. `resolve` then raises
   `ValueError: episode time ran backwards: 10:01:59.7 precedes ... 10:02:00`.
6. `EventBus.publish` catches the exception from the sync handler and logs it
   (`core/event_bus.py:74-79`). Nothing crashes.

**Reproduced end to end through a real `EventBus`**, with the marker only **100 ms** behind the
boundary (`f1_probe.py`):

```
tracked after sweep: 1
phase: RECLAIMED
transitions: (('SWEPT', ...06:44:55+00:00), ('RECLAIMED', ...06:46:00+00:00))
deadline: 2026-08-21 06:51:00+00:00
tracked after the late confirm: 0
rows written: []
rows after the deadline passed: []
```

The candidate is gone from `tracked`, no `EpisodeEvent` was returned, no row was written, and the
later bar closes cannot recover it because it is no longer tracked. This is exactly the failure the
phase exists to prevent - an episode that opens and quietly disappears - and it is invisible except
as a generic `Error in event handler` log line.

**It loses more than one row per occurrence.** `_confirm` iterates every tracked candidate
(`:203`), so a single marker can close one candidate and then raise on the next; the first one's
event is in the local `resolved` list and is discarded with the stack. Confirmed with two support
bins 20 ticks apart, reclaimed on different bars, one marker in both bands (`f1c_probe.py`):

```
state: [(4619.0, '...06:45:00+00:00', '...06:50:00+00:00'),
        (4621.0, '...06:46:00+00:00', '...06:51:00+00:00')]
RAISED: episode time ran backwards: 2026-08-21 06:45:59.900000+00:00 precedes the
        previous transition at 2026-08-21 06:46:00+00:00
tracked left: []
```

Both candidates were removed from `tracked` and **no event was returned for either**. `on_marker`
has the same shape at the outer level: it builds `resolved = self._expire(at)` first (`:167`) then
`resolved.extend(self._confirm(...))` (`:171`), so already-closed EXPIRED events are discarded too
if `_confirm` raises afterwards.

The bias is directional, which makes it worse than a random loss: only a candidate that had
already RECLAIMED and was about to be **PROMOTED** can reach this path. The numerator loses rows
the denominator keeps, so the measured base rate is biased **down** by an amount set by bus
scheduling jitter - which is precisely the quantity the log exists to measure and cannot itself
observe.

Suggested fix: swap the two statements in `_close` so removal happens only after `resolve`
returns, and give `_confirm` the forward guard `on_bar` gets for free - clamp a confirmation
stamped before `candidate.last_transition_at` up to that stamp rather than closing on it. Skipping
silently instead would just move the leak to the deadline, so clamping is the option that honours
locked decision 3.

### F2 [MAJOR] `EpisodeRunner.levels` is a delta-reconstructed mirror of a grid that discards its own state without emitting the deltas

`src/booksmart/episodes/runner.py:86` (`self.levels`), `:105-111` (`on_key_level`),
`:186-196` (`_match_level`); `src/booksmart/indicators/liquidity/heatmap.py:290-309`
(`NEW_LEVEL` fires **once**, only for `resting_prices - known_or_pending`), `:167-183`
(`reset_daily` clears `_known_resting_prices` and `_level_removed_miss_counts` with no event),
`:143-162` (`reset`, same), `:404-412` (the bin-width change, same).

The runner rebuilds the level grid from `NEW_LEVEL` / `LEVEL_REMOVED` deltas. The heatmap emits
`NEW_LEVEL` exactly once per price zone, when that zone first enters the resting set, and it emits
`LEVEL_REMOVED` only through the hysteresis path. There is no periodic republish, and there is no
`LEVEL_STRENGTHENED` producer in `src/` at all (the string appears only in the type's comment).

Three producers clear the heatmap's own `_known_resting_prices` **without** emitting the
corresponding `LEVEL_REMOVED`:

- `heatmap.reset_daily()`, called every CME session boundary from `main.py:4666`;
- `heatmap.reset(new_sym)` on a contract roll, `main.py:2734`;
- the key-level bin-width change, `heatmap.py:404-412`.

After any of them the heatmap re-emits `NEW_LEVEL` for whatever it rediscovers, but
`EpisodeRunner.levels` still holds every level it has ever been told about. So:

- **It grows monotonically for the life of the process**, which answers the unbounded-growth
  question in attack priority 4 directly. Bounded only by distinct price zones ever seen.
- **`_match_level` picks the nearest of a set that includes zones the grid deleted days ago.**
  `min(candidates, key=lambda item: (item[0], item[1]))` has no notion of live-versus-stale, so a
  stale entry sitting closer to the break price beats the live one.
- **The stale entry's `role` decides the trade side.** `_SIDE_BY_ROLE`
  (`detectors/stop_run_reclaim.py:54`) maps role to LONG/SHORT, so a zone that was resistance
  yesterday and is support today produces an episode logged on the wrong side, with the wrong
  `zone_width_ticks` feeding both the confirmation band and the `priors` column.

This also covers the "republished at a moved price" half of priority 4: because the old entry is
never removed, a republish at a moved price leaves **both** prices in `levels`, and the nearest-band
match silently arbitrates between them.

The contrast that makes this a defect rather than a design choice: `LevelReactionMonitor`, which
locked decision 2 names as the thing this generalizes, takes its levels as a **snapshot push**
(`indicators/liquidity/level_reaction.py:205 update_tracked_levels`) and has `reset` and
`reset_daily` (`:186`, `:197`) that the daily and roll handlers both call. The episode runner is
the only level consumer that reconstructs the grid from deltas, and the only one with no reset.

Suggested fix: give `EpisodeRunner` a `reset()` that clears `levels` (and decides explicitly what
happens to in-flight `tracked`), called from the same two places that call
`level_reaction_monitor.reset_daily()` and `.reset(new_sym)`. Expiring an unseen level after N
minutes does not work as an alternative, because the grid never republishes, so there is nothing to
re-see.

### F3 [MAJOR] The runner is not repointed on a contract roll, so post-roll rows carry the retired contract

`src/booksmart/main.py:2716-2786` (`_on_instrument_change`), against
`src/booksmart/episodes/runner.py:69-93` (`instrument` captured at construction) and
`main.py:2627-2633` (constructed once with `active_symbol`).

The roll handler repoints every other stateful level consumer - `heatmap.reset(new_sym)` (`:2734`),
`level_reaction_monitor.reset(new_sym)` (`:2735`), `delta.reset(new_sym)` (`:2736`),
`historical_level_provider.repoint(new_sym)` (`:2741`), `bar_feed.on_instrument_change` (`:2745`) -
and then rebinds `active_symbol` at `:2778`. `episode_runner` appears nowhere in that function.

Consequences, in descending order of what they cost the log:

1. `self.instrument` is frozen at the symbol captured at `:2628`, so every row written after the
   roll carries the **retired** contract in a NOT NULL column that the lookup index
   (`ix_pattern_episodes_lookup`, migration `:79-81`) is keyed on. Every per-product base rate then
   has to union a symbol that stopped trading, and nothing in the row says the symbol is wrong.
2. In-flight `tracked` candidates from the old contract survive the roll and are then resolved
   against new-contract bar closes and new-contract prices, producing rows whose verdict was
   decided on a different ladder.
3. `levels` keeps the old contract's prices, per F2. On a GC roll that is a price offset of dollars,
   so `_match_level` matches against a grid that is systematically displaced.

Suggested fix: the same `reset(new_instrument)` hook F2 needs, called from `_on_instrument_change`
alongside `level_reaction_monitor.reset(new_sym)`, setting `self.instrument` and
`self.detector.instrument` and clearing `levels` and `tracked`. Decide explicitly whether in-flight
candidates are resolved (INVALIDATED at the roll) or dropped; locked decision 3 argues for
resolving them, since dropping is another opened-but-never-logged hole.

### F4 [MAJOR] The reclaim window is counted in minutes-with-prints, so it stretches without bound across any gap in the tape

`src/booksmart/episodes/runner.py:163-184` (`on_trade` / `_close_minute`),
`detectors/stop_run_reclaim.py:184-200` (`on_bar` decrements `bars_left` once per call),
`:38` (`RECLAIM_WINDOW_BARS = 3`).

`on_bar` is driven exclusively by `_close_minute`, which fires only when a trade arrives carrying a
minute later than `self.open_minute`. **A minute with no prints is never closed at all**, so
`bars_left` does not decrement, and the three-bar reclaim window measures three
*minutes-that-printed* rather than three minutes. Priority 3 asks whether that is right; it is not,
and it changes verdicts rather than only stretching a stamp.

Probe (`f4_probe.py`), same sweep, same level, only the print density varying:

| Case | Tape | Result |
|---|---|---|
| A | dense, every minute prints | `INVALIDATED` at `06:48:00` - correct, 3 bars |
| B | 06:46 and 06:47 print nothing | `INVALIDATED` at `06:50:00` - 5 wall-clock minutes |
| C | the dead minutes are where price returned | phase `RECLAIMED` at `06:51:00` - **the invalidation became a reclaim**, six minutes after the window should have closed |
| D | break at 20:59:30, CME halt, tape resumes 22:00 | `RECLAIMED`, transitions `SWEPT 20:59:30` -> `RECLAIMED 22:01:00`, **61.5 minutes** |

Case C is the one that matters: this is not a cosmetic stamp error, it converts a
denominator row into a numerator row. Case D shows the unbounded form - the CME daily halt is a
guaranteed, daily, hour-long gap, and any sweep in the last minutes before 21:00 UTC gets an
hour-plus reclaim window. The row still records `reclaim_window_bars: 3` in `priors`, so the stored
prior contradicts the stored outcome and nothing downstream can tell.

Thin overnight and pre-session tape produces the same effect continuously in a milder form, which
means the bias is correlated with session - exactly the axis the `session_bucket` column exists to
fit on.

**The fixture cannot see this.** All four captured episodes in
`tests/fixtures/stop_run_reclaim_tape.json` have perfectly contiguous 60-second bars, because they
were captured from busy RTH windows (`scripts/extract_stop_run_fixture.py`, `BEFORE = "10 minutes"`
/ `AFTER = "20 minutes"` around hand-picked sweeps). A recording cannot separate behaviours the
recorded tape never exercised; this is the structural blind spot priority 7 asks about, and this is
what is sitting in it.

Suggested fix: close empty minutes explicitly. The runner already knows the arriving print's
minute, so on a jump of more than one minute it can emit a bar close per skipped minute (carrying
the last known close), which keeps "event, not clock" intact - the skipped closes are still derived
from the arriving event's stamp, and a replay of the same tape produces the same closes. If instead
a gap is meant to abandon the candidate, that needs to be a stated decision with an EXPIRED row, not
silence.

### F5 [MAJOR] The marker confirmation route tests a price-position label as though it were a defending side

`detectors/stop_run_reclaim.py:56-58` (`_DEFENDING_SIDE` and its comment), `:206` (the check),
against `src/booksmart/indicators/liquidity/dynamics.py:448`:

```python
side = "SELL" if price > self._last_mid_price else "BUY"
```

The `side` field on `LiquidityMarkerEvent` is **purely geometric**: it records whether the bin sits
above or below the last mid, nothing else. `implication` is derived the same way. The event carries
no field describing who is stacking or defending.

The detector's comment asserts the opposite semantic - "A seller absorbing at a reclaimed support is
not confirming a long" - and the unit arm is named `"wrong-side"`, so both the code comment and the
test name claim a distinction the event cannot supply. What `_DEFENDING_SIDE` actually filters on is
whether the marker's bin was above or below the mid at the moment the heatmap frame was built.

The fixture proves it directly. Episode 1714 carries two `DEFENDED_LEVEL` markers at the **same
instant**, `06:45:51.274798`:

- `4620.0` -> `side = "BUY"`
- `4620.7` -> `side = "SELL"`

Both are inside the 20-tick confirmation band of the same candidate, 0.7 dollars apart, and they
disagree only because the mid fell between the two bins. Whichever one arrives is what decides
whether the episode promotes.

This is not a corner case in the log: **both PROMOTED fixture episodes (1714 and 1745) promote
through this route**, so this filter is what produces the numerator the phase exists to measure.
The practical effect is a coin flip weighted by where the mid happened to sit relative to the level
when the frame was cut - and since a reclaim is by construction price moving back through the level,
the mid is near the level exactly when the marker fires, which is when the label is least stable.

Suggested fix: this is a design decision rather than a code fix, so it goes back to the operator.
Either drop the side filter on the marker route and rely on the band alone (recording that the
route is side-agnostic), or add a genuine defending-side field to `LiquidityMarkerEvent` upstream.
What must not stand is the current state, where the comment, the test name and the `priors` column
all claim a semantic the data does not carry.

### F6 [MINOR] The log-only guard is partly theatre, and cannot see the most likely way the property breaks

`tests/episodes/test_episode_runner.py:324-338`.

The guard scans `episodes/*.py` for import lines matching a forbidden substring list. Two gaps,
both probed (`f4_probe.py` case E):

```
caught=False  '        from booksmart.telegram.bot import TelegramBot'
caught=False  '    from booksmart.signals.engine import SignalEngine'
caught=False  'import booksmart.ai'
caught=False  'from booksmart import ai'
caught=True   'from booksmart.telegram.bot import TelegramBot'
```

`line.startswith(("import ", "from "))` misses every **indented** import - which is the idiom this
repo uses at the equivalent seam, `main.py:2519` being a function-local
`from .episodes.runner import EpisodeRunner`. The `"ai."` needle also misses both non-`from` forms
of the same package.

The larger gap is that an import scan is the wrong instrument for the stated property. The
requirement is "publishes nothing and reaches no delivery path", and `EventBus` is **already
imported** at `runner.py:44` for the subscribe call. A future `self._bus.publish(...)` would need
no new import at all and this guard would stay green. There is no arm anywhere in the four test
files for the "no event of its own" half of the requirement.

Suggested fix: keep the import scan but strip the line before matching, and add the arm the property
actually needs - run the full replay with a bus whose `publish` and `publish_sync` are spies, and
assert the spies recorded nothing. That is one fixture replay away, since
`test_the_recorded_tape_replays_to_the_expected_verdicts` already drives the runner end to end.

### F7 [MINOR] The M16 equivalence argument is right by accident, and the reasoning it records will not hold

The stated justification for M16 (the seeding guard on `on_absorption`) surviving is that "with
`on_sweep` gated nothing can be tracked". That is a property of the **startup call sequence**, not
of the code.

`ReplaySeeder.reseed_svi` opens a second seeding window mid-process
(`src/booksmart/backfill/seeder.py:397` sets the flag, `:418` clears it in a `finally`), scheduled
from `main.py:4629`. At that point the detector is warm and `tracked` can be non-empty, so the
premise "nothing can be tracked" is false during that window.

The mutant is nonetheless still equivalent today, for two different reasons: `reseed_svi` replays
only into `svi.on_trade` (`:406-415`) and publishes no `AbsorptionEvent`, and it runs inside the CME
daily halt where live absorptions are near-absent. So the conclusion holds and the argument does
not.

Worth recording because the same argument would license removing the guards on `on_marker` and
`on_trade`, and those two are genuinely load-bearing (`_remember_pull` and the
`open_minute` / `_close_price` tracking both mutate state with `tracked` empty).

There is a second-order point on the same window: during `reseed_svi` the `on_trade`, `on_marker`
and `on_bar` inputs are all gated, so any in-flight candidate silently stops receiving the events
that would resolve it. Impact today is near-zero because the window sits in the halt, but it is the
same root as F2 - the runner has no notion of an interruption it must resynchronise after.

### F8 [MINOR] `_already_tracked` uses exact float equality, so adjacent bins double-count one break

`detectors/stop_run_reclaim.py:234-238`.

The duplicate guard compares `candidate.level_price` with `==`. Two adjacent support bins 20 ticks
apart are two distinct floats, so a break through the pair opens **two** candidates. A single
`DEFENDED_LEVEL` between them is inside the full `zone_width_ticks` band of both (`:209-211`) and
confirms both, so one market event produces two rows - two in the denominator and, on a promotion,
two in the numerator.

Demonstrated as a side effect of the F1 amplification probe, where levels 4619.0 and 4621.0 both
tracked simultaneously and one marker at 4620.0 matched both bands.

The base rate is not wrong in expectation if it happens uniformly, but it is not uniform: it happens
only where the grid produced two bins close together, which is where liquidity was thick, which
correlates with the outcome being measured.

Suggested fix: dedupe on band overlap rather than on exact price - treat a new sweep whose level is
within an existing candidate's zone as already tracked.

---

## Open questions

Neither confirmed nor refuted; both need an operator or author decision rather than more probing.

1. **In-flight candidates at process shutdown and at session end.** Locked decision 3 says an
   episode that opens must end up logged exactly once. A candidate sitting in `tracked` when the
   process stops is never logged at all, and nothing drains `tracked` on shutdown. The same applies
   at the daily reset. Whether that counts as a violation depends on whether "opens" means "opened
   and the process survived to resolve it", which the plan does not say. It is a smaller hole than
   F1 (bounded by restarts rather than by bus jitter) but it is the same shape.
2. **The confirmation band is twice the matching band, deliberately or not.** `_match_level` matches
   a break within **half** `zone_width_ticks` (`runner.py:189-193`), while `_confirm` accepts a
   marker within the **full** `zone_width_ticks` either side (`:209-211`), so the confirmation
   region is four times the width of the region that could have opened the candidate. Both are
   documented in their own comments and the wider one is recorded in `priors`, so this may be
   intended; it is flagged because the two numbers come from the same field and read as though they
   were the same band.

---

## Refuted suspicions

Recorded because a refuted suspicion is a result. Each was investigated to a command or a probe, not
waved off.

1. **Three-layer column agreement.** Suspected drift between the migration DDL, `EpisodeLogModel`
   and `episode_event_to_row_dict`, which would surface only as a dropped batch. **Clean.** All
   three agree on every column name and every nullability. The row dict omits exactly `id` and
   `created_at`, both server-defaulted. Feeding Python floats into `Numeric(12,4)` / `Numeric(10,2)`
   over `postgresql+asyncpg` follows the `refill_episodes` precedent from migration 0038, so it is
   not a new risk. The `_TABLES` key `pattern_episodes` resolves to `EpisodeLogModel`.
2. **Double resolution.** Suspected a candidate could be closed twice and counted twice. **Cannot
   happen.** `_close` removes from `tracked` first, so a second close raises on `list.remove`, and
   `resolve` independently raises on an already-resolved candidate (`base.py:_require_open`). The
   same ordering that causes F1 is what makes this safe; fixing F1 by swapping the two lines must
   keep a guard here.
3. **Mutating `self.tracked` while iterating it.** Suspected skipped candidates. **Safe
   everywhere.** `_expire` (`:217`), `on_bar` (`:187`) and `_confirm` (`:203`) all iterate over
   `list(self.tracked)` snapshots.
4. **`on_bar` hitting the same backwards-stamp raise as F1.** **Cannot happen.** Every closing stamp
   reachable from `on_bar` is the bar boundary, which is monotonically increasing and always `>=`
   the last transition by construction. F1 is specific to the marker route, which is the only one
   whose stamp comes from a different stream.
5. **`_expire` plus `_confirm` losing rows inside one call.** I initially claimed this; working the
   timing constraints through refutes it - `deadline_A <= at` and `at < reclaim_B` and
   `reclaim_B < deadline_A` is a contradiction. The reachable amplification is inside `_confirm`'s
   own loop, which is what `f1c_probe.py` demonstrates instead. Recording the correction because the
   first form is the one that reads as obvious.
6. **Seeding suppression leaking replayed tape into live state.** Suspected a replayed sweep could
   open a real candidate. **Sound at startup.** `_seed_trade_indicators` calls `absorption.on_trade`
   directly, so `SweepEvent` and `AbsorptionEvent` genuinely do reach the bus during seeding, which
   makes the `on_sweep` / `on_absorption` guards load-bearing rather than decorative. No `TradeEvent`
   and no key-level event is published during seeding at all, because `process_feed` starts only
   after the seed completes (`main.py:6775`). The mid-episode boundary asked about in priority 5 is
   covered by F7 rather than being a leak: the risk at `reseed_svi` is events being *dropped*, not
   replayed state reaching the store.
7. **The minute-boundary stamp being off by one.** Suspected the reclaim window was shifted a bar.
   **Correct as written.** A sweep at 10:00:30 sees its own bar close at 10:01:00, so the bar the
   sweep happened in is counted, which matches "counted from the sweep bar inclusive". The late-print
   guard (`runner.py:174-176`) correctly refuses to move a close that has already been judged. The
   defect on this axis is F4 (missing minutes), not the stamp.

---

## What I verified

**Mechanical gates, both run at `09018a00` with the scoped files byte-identical to the working
tree:**

```
PYTHONPATH=src python -m pytest tests/episodes -q
87 passed, 174 warnings in 3.39s

python -m ruff check src/booksmart/episodes scripts/extract_stop_run_fixture.py \
    tests/episodes alembic/versions/0040_pattern_episodes.py
All checks passed!
```

The suite being green is consistent with every finding above: F1 needs two independent streams and
is unreachable in an ordered single-stream replay; F4 needs a gap the fixture does not contain; F5 is
a semantic the tests assert in the same direction the code assumes; F2 and F3 live in `main.py`
wiring the tests do not exercise.

**Probes written and run** (scratchpad, not in the repo):

| Probe | What it settled |
|---|---|
| `f1_probe.py` | F1 end to end through a real `EventBus` at 100 ms of skew - zero rows written |
| `f1b_probe.py` | Refuted the `_expire` + `_confirm` same-call amplification (item 5 above) |
| `f1c_probe.py` | F1 amplification: two candidates, one marker, both rows lost |
| `f4_probe.py` | F4 cases A-D, and the F6 guard-predicate cases |

**Read and reviewed clean:** `episodes/__init__.py`, `events.py`, `store.py`,
`detectors/__init__.py`, the batch-writer `_TABLES` entry, `killzones/scheduler.py`
`get_current_session` (four buckets covering 24h with no gap, so `session_bucket` cannot be NULL),
and all four test files.

**What I could not check.** No read of production `public.pattern_episodes` - migration 0040 is in
the repo and I did not verify whether it is applied to the running database, and the table would be
empty anyway since P2 is unshipped. The fixture cannot be re-captured without the live stack, so F4
and F5 rest on the recorded tape plus synthetic probes rather than on fresh capture. I did not re-run
mutation testing, per the brief.

---

## Verdict

**REJECT.**

F1 is a blocker on its own terms: it silently destroys exactly the rows locked decision 3 exists to
guarantee, it is reachable at 100 ms of ordinary inter-stream skew, it can take several rows per
event, and it is biased against the numerator so the resulting base rate is wrong in a fixed
direction with nothing in the log to reveal it. A layer whose entire purpose is a trustworthy
denominator cannot ship with a path that deletes candidates and writes nothing.

F2, F3, F4 and F5 each independently corrupt the base rate the log is built to measure - stale
levels choosing the side, a frozen instrument label, a reclaim window that silently stretches across
every session gap, and a confirmation filter that reads a geometric label as a semantic one. F4 and
F5 both change verdicts, not just stamps.

The framework in `base.py` is well made: the forward guard, the resolve-once guard, the naive-datetime
rejection and the three-verdict discipline are the right structure, and the raise in F1 is that
framework doing its job while the caller mishandles it. The defects are concentrated in the detector's
closing path and in the runner's model of the outside world, not in the design.
