# Tracker: cross signal levels on every print, not the first print of each second (D573)

Autonomous bug fix, found during the T3 comparison (`tasks/llm-compare-t3-2026-09-18.md`). The live
tracker checks stops and targets only on the first print of each exchange second
(`main.py:6551-6560` at `386e0d20`), so a level touched later in the same second is never seen. It
is the unbuilt second half of O2 (`docs/signal-review/2026-09-05/diagnosis.md:369-379`, "sampling
the second's high and low"); D519 built the first half and `prior-findings.md:22` (2026-09-13)
records that the second half has no implementing row.

## CONTRACT

Deliverables:
1. Prefactor: the once-per-second throttle moves out of `main.py` into
   `AIOrchestrator.check_signal_levels`, behaviour-preserving, touching no file under `tests/`.
2. Red: three tests at the `check_signal_levels` seam that fail on the prefactor (a LONG stop, a
   SHORT stop and a LONG target, each crossed by a later print in the same exchange second), plus
   one guard that the path sampler still takes only the first print of each second. Committed
   alone.
3. Green: `check_signal_levels` crosses levels on every print; the placement-path sampler keeps the
   first-print-of-each-second grid.
4. Record: the D573 row in `docs/work-inventory.md`, the replay script at
   `tasks/tracker-intra-second-sim.py`, and the review report at
   `docs/tracker-intra-second-review.md`.

Checks that decide done:
- `PYTHONPATH=src python -m pytest tests -q` green: the baseline at `386e0d20` is 8,229 passed,
  1 skipped, 26 deselected, and done is 8,233 passed with nothing else moved.
- `python -m ruff check --no-cache src scripts tests` clean.
- At the red commit exactly the three level tests fail, each on a missing STOP_HIT or TARGET_HIT,
  and the guard passes.
- `git show --stat` of the prefactor lists no path under `tests/`.
- The mutation matrix below is run, each mutant killed or recorded with its reason.

Anti-goals: no change to `SignalPathSampler`, `scripts/replay_signal_construction.py` or the
path's once-per-second grid; no change to stop-first ordering, hit idempotence or the CLOSED
status on a full ladder; no pruning of `_active_signals`; no rewrite of any stored signal outcome
(426, 553 and 580 stay as recorded); no deploy.

**FROZEN:** 2026-09-18

## STATUS

- **2026-09-19:** the operator approved the fix and named Union Alpha through opencode at `xhigh`
  as its implementer (`tasks/operator-rulings.md`, 2026-09-19). No such model is reachable from
  opencode 1.18.31 or models.dev; asked, the operator chose Muse Spark 1.3 on opencode.
- **STATUS (2026-09-19):** IMPLEMENTING on `opencode/muse-spark-1.3-contributor-free` at
  `--variant xhigh`, one FOREGROUND `opencode run --dir ..\booksmart-terminal-wt-tracker --auto`
  per step (steps 1, 2, 3 in order), because the harness sweep culls tracked background tasks and
  each step fits a 600 s foreground call. Base `436f27bb`. Per-step brief in the session
  scratchpad as `muse_step<N>.txt`, output as `muse_step<N>.out`. Check what a run left:
  `git -C ..\booksmart-terminal-wt-tracker log --oneline 436f27bb..` and `status --short`.
  Host at about 05:25Z: 988 MB available, a peer session's opencode leg (PID 11828) running.
  Step 1 done: `5ab953a5` (05:29:25Z to 05:33:08Z), exactly as written, 51 passed, ruff clean,
  src only. Step 2 done: `6799d848`, red verified here at 3 failed, 52 passed, each on
  `published []`. It dropped `from __future__ import annotations` because the plan's import
  block left it out, a plan defect. Step 3 done (05:36:01Z to 05:38:44Z): green `c5c32183`,
  `orchestrator.py` only, diff matches the brief; `31f2ae84` restores the future import. Verified
  here: 55 passed. Worktree at `31f2ae84`: 8,233 passed, 1 skipped, 26 deselected in 544.99 s;
  ruff `--no-cache` clean. Mutation matrix run by `mutate_tracker.py` (scratchpad), bytes
  restored and worktree clean after: M1 fails the three level tests (`[] == ['STOP_HIT']` twice,
  `[] == [('TARGET_HIT', 0)]`); M2, M3, M4 fail the guard on `5 == 2`; M6 fails it on `3 == 2`;
  M5 survives, as planned. D573 row updated.
  NEXT: review, one `opus-reviewer` leg at max, range `436f27bb..31f2ae84` of branch
  `tracker-intra-second`, scope the CONTRACT and the three touched files. Report path
  `docs/tracker-intra-second-review.md`; check with `ls docs/tracker-intra-second-review.md`.
  DISPATCHED at about 05:53Z as a background Agent leg (`opus-reviewer`, single leg, Codex not
  run: no access).
- **STATUS (2026-09-20):** REVIEWED, round 1 of at most two, and no round 2 is planned: the
  verdict is APPROVE WITH FIXES with no blocker, and every fix it asked for is applied. The leg
  itself died on the account's weekly Opus limit after writing the whole report, so only the flip
  of its own STATUS line to complete is missing from
  `docs/tracker-intra-second-review.md`, saved at `08599df2`. It wrote 10 findings, verified 8 and
  refuted 2. `.gitignore:225` already un-ignores `docs/*-review.md`, so the planned `.gitignore`
  edit was unnecessary. Its two code fixes went to Muse as one brief: `ea1122ac` (F3, the sampler
  guard) and `2723cc1e` (F4, the call-site comment). F3 matters: the old guard asserted a count
  and nothing about which prints were sampled, so three second-key mutants passed it. Re-run after
  the fix, M1 to M6 still behave as the matrix says and the new guard also kills a minute-blind
  key, a `round()` key and a wall-clock sample time. The record fixes (F1's premise split, X2, X3,
  X5) are in this file, `docs/work-inventory.md` and `tasks/placement-path-parse-plan.md`, which
  gains a done criterion that fails on the defective state. X1, a pre-existing roll-seam defect
  outside this contract, is **D574** with its trigger, and the freeze plan carries the correction
  to its fan-out conclusion. Merged into main as `6bab4e30`, no rebase, so all six shas hold, and
  pushed (`4323f02e..6bab4e30`). Main's `src`, `tests`, `alembic` and `pyproject.toml` are
  byte-identical to `2723cc1e`, so the branch's green run covers main: 8,233 passed, 1 skipped, 26
  deselected in 275.06 s, ruff `--no-cache` clean. Prose gate `scripts/vale_changed.py` clean on
  the four record files, one Oxford comma fixed. DONE, except that the worktree stays: it holds
  three untracked files belonging to the peer session (`tasks/fetch_body_images.py`,
  `tasks/fetch_es_daily_plans.py`, `tasks/sitemap.xml`), so `git worktree remove` refuses and
  `--force` would destroy them. NEXT: nothing here. Not deployed, by the contract's anti-goals; the
  fix reaches production on the next deploy, which will also carry peer commits.
- **STATUS (2026-09-18):** PAUSED. The GLM leg was stopped by Claude Code's memory-pressure reaper at about
  21:01:30Z, about 40 s in, while it was still reading the plan. It made no commits and left the
  worktree clean (`log 436f27bb..` empty, `status --short` empty). The reaper's instruction is not
  to relaunch without the operator's word, so this waits on that. Host at 21:01:41Z: 3,897 MB
  physical free of 16,075, with `vmmemWSL` holding 3,616 MB.
- **LAST UPDATED:** 2026-09-20T08:31Z
- **Launch note:** two launches failed before any session started, so the worktree was untouched
  by them. `Start-Process -FilePath cline` answers "%1 is not a valid Win32 application" because
  `cline` is an npm shim, and Git Bash does not have `%APPDATA%\npm` on its PATH (exit 127). What
  works is PowerShell's call operator, `& cline ...`, with the double quotes stripped from the
  brief first, because PowerShell 5.1 mangles embedded quotes in a native argument.
- **DONE:**
  - Baseline at `386e0d20`: 8,229 passed, 1 skipped, 26 deselected in 268.56 s.
  - Plan, sim and D573 row: `436f27bb`.
  - Worktree `..\booksmart-terminal-wt-tracker` on branch `tracker-intra-second` at `436f27bb`.
- **NEXT:** the GLM leg is running on the Implementation brief below:
  `cline -c ..\booksmart-terminal-wt-tracker -m z-ai/glm-5.3-flash --thinking xhigh
  --auto-approve true`, base commit `436f27bb`, scope the three files the brief names. Its report
  is its stdout, captured to the session scratchpad as `cline_tracker.out`, which dies with the
  session; the commits are what survive. Check for what it left:
  `git -C ..\booksmart-terminal-wt-tracker log --oneline 436f27bb..` (expect three commits) and
  `git -C ..\booksmart-terminal-wt-tracker status --short`. Then verify per the CONTRACT checks
  and run the mutation matrix.
- **DECIDED:**
  - Check every print rather than gate on a new intra-second high or low. The gate was designed
    first and is also exact on the sample (0 of 125 differ), but it saves under half a percent of
    one core at the busiest second measured, so it does not earn its extra state (Premises).
  - The throttle's state stays one integer on the orchestrator, not a helper class: it has one
    use.
  - No per-instrument keying: the only caller passes the process's one active instrument.
  - Review is one `opus-reviewer` leg at max, stated as single-leg: this touches the live
    signal-outcome path.
  - Commit and push, do not deploy. A deploy would also ship other sessions' commits.
- **OPEN:** none.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| The live throttle checks only the first print of each exchange second | mechanism | `main.py:6551-6560` at `386e0d20` | 2026-09-18 |
| That call site is the only caller of `check_signal_levels` in `src` and `scripts` | measured | Grep `check_signal_levels\(`: `main.py` 1, `orchestrator.py` 1 (the definition), tests 28 | 2026-09-18 |
| Under the throttle 3 of 125 post-sprint outcomes differ from checking every print | measured | `tasks/tracker-intra-second-sim.py` in `booksmart-booksmart-1`: `{"signals": 125, "with_prints": 125, "throttle_differs": 3, "extreme_differs": 0}` | 2026-09-18 |
| One of the three is a stop-out recorded as a T3 winner | measured | same run: NQ 553 (`140926NY6`, SHORT), every print gives STOP at 18:00:27.83Z, the throttle gives T1>T2>T3 | 2026-09-18 |
| The other two: ES 426 (every print T1>STOP, throttle STOP) and GC 580 (every print STOP, throttle T1>STOP with the stop 37 min late) | measured | same run: 426 stop 11:59:21.59Z every vs 11:59:22.27Z throttle; 580 stop 15:09:55Z every vs 15:47:11Z throttle | 2026-09-18 |
| No existing test passes `exchange_timestamp`, so a gate keyed on it leaves all 28 test calls unchanged | measured | Grep of `tests/ai/test_orchestrator_lifecycle.py`: every call is `check_signal_levels("GCM6", <price>)` | 2026-09-18 |
| At the caller `exchange_timestamp` is always a `datetime` | mechanism | `TradeEvent.exchange_timestamp: datetime` (`core/types.py:141`); `main.py:6553` already dereferences it unguarded | 2026-09-18 |
| At the caller `price` is always numeric, so a gate placed after the type check sees every print | mechanism | `TradeEvent.price: float` (`core/types.py:142`) | 2026-09-18 |
| The replay mirrors the path grid as the first print of each exchange second | mechanism | `replay_signal_construction.py:777-790` `_downsample_per_second` | 2026-09-18 |
| A mech candidate carries no entry-zone bounds, so no path is attached on that route | mechanism | `orchestrator.py:4262-4264` returns when the entry-zone bounds are None; `tests/ai/test_mech_candidate.py:719-733` pins that a mech candidate has none | 2026-09-18 |
| 0 of the 102 signal rows of the 14 days to 2026-09-19 carry `placement_path`, so the defect below is inert today | measured | `select count(*) filter (where payload ? 'placement_path'), count(*) from booksmart_data.signals where generated_at >= now() - interval '14 days'` | 2026-09-19 |
| The LLM-micro fallback can still attach a path to a live signal, so "inert" is a population fact and not a guarantee | mechanism | `orchestrator.py:1398-1452` falls back when the directive's producer is not `mech`, `:228-250` parses the Entry Zone line, `:1813-1815` attaches the path; 27 LLM rows carried paths 2026-07-20 to 2026-08-04 (`tasks/placement-path-parse-plan.md` P17, P18) | 2026-09-19 |
| **Reason not to gate:** one call costs 0.55 µs with no signal, 2.13 µs with one ACTIVE, 11.74 µs with five, and 10.62 µs with one ACTIVE plus 100 finished | measured | `bench_levels.py` (scratchpad), 200,000 calls per row on this host, a print that hits nothing | 2026-09-18 |
| **Reason not to gate:** in NQ's busiest second of 2026-09-14 RTH (405 prints) a new-extreme gate still admits 266 | measured | SQL window over `public.trades` NQU6 13:30-20:00Z; top five seconds admit 266/405, 225/369, 82/330, 177/309, 163/292 | 2026-09-18 |
| **Reason not to gate (inference):** at the measured worst row, checking every print at that peak costs 405 x 11.74 µs = 4.8 ms per second, under 0.5% of a core, and the gate would save about a third of that | mechanism | arithmetic on the two rows above | 2026-09-18 |
| **Reason not to gate (inference):** five ACTIVE together with finished signals was never measured; extrapolating the bench rows linearly gives about 20 µs a call, about 8 ms per second at 405 prints, under 1% of a core | mechanism | linear extrapolation of the bench row above; review X5 re-ran the bench on the green tree at 9.22 and 11.39 µs with five ACTIVE | 2026-09-19 |
| No directional signal from the last 14 days is ACTIVE now | measured | `booksmart_data.signals`, last 14 days by `payload->>'status'`: 0 ACTIVE | 2026-09-18 |
| `_active_signals` is never pruned, so finished signals are skipped on every call for the life of the process | measured | Grep `_active_signals` in `orchestrator.py`: only assignments and reads, no `pop`, `del` or `clear` | 2026-09-18 |

## What changes, and what it leaves

After the fix a stop or target touched at any print is seen at that print. The path sampler still
takes the first print of each second, so the replay applies the same grid rule. It is not an exact
mirror, for three pre-existing reasons the review sets out (X3): prints sharing a `ts` have no
defined order in the replay's query, the live path cannot sample the rest of its own emission
second while the replay's window starts at the emission time, and `public.trades` has permanent
holes inside RTH.

Two consequences, recorded rather than fixed because both sit outside this contract:

- A production STOP_HIT or CLOSE can now land on a print the sampler does not see, which leaves
  that signal's `placement_path` non-terminal. It is inert today because no live signal carries a
  path (Premises, measured 2026-09-19). It is the same class as the existing CLOSED-while-PENDING
  case and the confirm-INVALIDATED case (`orchestrator.py:3605`). Trigger to revisit: any live
  signal carrying `placement_path`, which `tasks/placement-path-parse-plan.md` is written to
  produce on every mech signal, and which the LLM-micro fallback can produce today with no plan at
  all. The model to adopt then is the replay's, which treats the path as independent of production
  STOP and CLOSE events; land it with the O1 test the review quotes
  (`docs/tracker-intra-second-review.md`, F3).
- `main.py`'s feed loop has no test, so restoring a throttle there is a mutant nothing kills
  (M5 below). The change there is a deletion.

## Implementation brief

For the implementer. Work only in the worktree you were started in, on branch
`tracker-intra-second`. Touch only `src/booksmart/main.py`, `src/booksmart/ai/orchestrator.py` and
`tests/ai/test_orchestrator_lifecycle.py`. Do not edit this plan file. Every command below
finishes in under 30 s; do not run the full suite. Make exactly three commits, in this order, with
the messages given, and do not bypass the hooks.

Test command (about 6 s), used after every step:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/ai/test_orchestrator_lifecycle.py tests/signals/test_path_metrics.py -q -p no:cacheprovider
```

Lint command:

```powershell
python -m ruff check --no-cache src/booksmart/main.py src/booksmart/ai/orchestrator.py tests/ai/test_orchestrator_lifecycle.py
```

### Step 1, prefactor: move the throttle into the orchestrator

In `src/booksmart/main.py`, delete this line (about line 6402), leaving the blank line above it:

```python
        last_signal_level_second: int | None = None
```

and replace this block (about lines 6551-6560):

```python
                        # Cross active signals against the latest print for
                        # TARGET_HIT / STOP_HIT, throttled to once per trade second.
                        second = int(event.exchange_timestamp.timestamp())
                        if second != last_signal_level_second:
                            await orchestrator.check_signal_levels(
                                active_instrument,
                                event.price,
                                event.exchange_timestamp,
                            )
                            last_signal_level_second = second
```

with:

```python
                        # Cross active signals for TARGET_HIT / STOP_HIT; the
                        # orchestrator decides which prints it acts on.
                        await orchestrator.check_signal_levels(
                            active_instrument,
                            event.price,
                            event.exchange_timestamp,
                        )
```

Check that `last_signal_level_second` no longer appears anywhere in `src/`.

In `src/booksmart/ai/orchestrator.py`, `__init__`, directly after
`self._dirty_placement_paths: set[str] = set()` (about line 514), add:

```python
        # Exchange second of the last print check_signal_levels acted on.
        self._last_print_second: int | None = None
```

In `check_signal_levels`, directly after

```python
        if not isinstance(last_price, (int, float)):
            return
```

add:

```python
        if isinstance(exchange_timestamp, datetime):
            second = int(exchange_timestamp.timestamp())
            if second == self._last_print_second:
                return
            self._last_print_second = second
```

Run the test and lint commands: expect all passed and clean, with no test file changed. Commit
only the two source files:

```
refactor(signals): move the level throttle into the orchestrator

The once-per-second throttle on check_signal_levels moves from the
feed loop in main.py into the orchestrator, keyed on the exchange
timestamp. Behaviour is unchanged: the only caller always passes one.
Prefactor for D573.
```

### Step 2, red: pin a level crossed inside a second

In `tests/ai/test_orchestrator_lifecycle.py`, make the imports read:

```python
import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.core.types import SignalUpdated
from booksmart.signals.construction import locked_construction_params
from booksmart.signals.path_metrics import SignalPathSampler
```

Append at the end of the file:

```python
# check_signal_levels: a level crossed inside one exchange second (D573)

_T = datetime(2026, 9, 14, 18, 0, 27, 100_000, tzinfo=timezone.utc)


def _at(seconds: float) -> datetime:
    return _T + timedelta(seconds=seconds)


async def test_long_stop_crossed_inside_a_second_publishes_stop_hit():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4450.50, _at(0.0))
    await orch.check_signal_levels("GCM6", 4446.90, _at(0.5))
    await _drain()

    published = [e.update_type for e in captured]
    assert published == ["STOP_HIT"], (
        f"LONG stop 4447.00, second print of the second at 4446.90: published {published}"
    )
    assert sig["status"] == "INVALIDATED"


async def test_short_stop_crossed_inside_a_second_publishes_stop_hit():
    orch, captured = _make_orchestrator()
    sig = _short_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4449.50, _at(0.0))
    await orch.check_signal_levels("GCM6", 4453.10, _at(0.5))
    await _drain()

    published = [e.update_type for e in captured]
    assert published == ["STOP_HIT"], (
        f"SHORT stop 4453.00, second print of the second at 4453.10: published {published}"
    )
    assert sig["status"] == "INVALIDATED"


async def test_long_target_touched_inside_a_second_publishes_target_hit():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4450.50, _at(0.0))
    await orch.check_signal_levels("GCM6", 4453.00, _at(0.5))
    await _drain()

    hits = [(e.update_type, e.target_index) for e in captured]
    assert hits == [("TARGET_HIT", 0)], (
        f"LONG T1 4453.00, second print of the second at 4453.00: published {hits}"
    )


async def test_path_sampler_takes_only_the_first_print_of_each_second():
    params = locked_construction_params("GC")
    orch, captured = _make_orchestrator(
        archetype_construction_mode="shadow", construction_params=params
    )
    sig = _long_signal()
    sig["placement_path"] = SignalPathSampler(params.tick).initialize(
        signal_type="LONG",
        entry_price=4450.00,
        entry_zone_low=4449.00,
        entry_zone_high=4451.00,
        emission_price=4450.00,
        emitted_at=_at(-1.0),
        stop=4447.00,
        targets=[4453.00, 4456.00],
    )
    orch._active_signals[sig["id"]] = sig

    prints = ((0.0, 4450.50), (0.2, 4451.50), (0.4, 4448.00), (0.6, 4450.00), (1.0, 4450.20))
    for seconds, price in prints:
        await orch.check_signal_levels("GCM6", price, _at(seconds))
    await _drain()

    assert captured == []
    samples = sig["placement_path"]["sample_count"]
    assert samples == 2, f"five prints across two exchange seconds: path took {samples} samples"
```

Run the test command. Expect exactly three failures, the three `..._inside_a_second_...` tests,
each because nothing was published (`published []` or `hits []`), and the guard
`test_path_sampler_takes_only_the_first_print_of_each_second` passing. If anything else fails, or
a failure has another cause, stop and report it; do not change source to make it pass. Run the
lint command. Commit only the test file:

```
test(signals): pin level crosses inside an exchange second

A stop or target touched by a later print in the same exchange second
is never seen, because check_signal_levels acts only on the first
print of each second. Three tests fail on that; the guard pins that
the placement path keeps its once-per-second grid. Red for D573.
```

### Step 3, green: cross levels on every print

In `orchestrator.py`, `__init__`, change the comment added in step 1 to:

```python
        # Exchange second of the last print, so the path is sampled once per second.
```

In `check_signal_levels`, replace the block added in step 1:

```python
        if isinstance(exchange_timestamp, datetime):
            second = int(exchange_timestamp.timestamp())
            if second == self._last_print_second:
                return
            self._last_print_second = second
```

with:

```python
        # Levels are crossed on every print; the path keeps the replay's
        # first-print-of-each-second grid (D573).
        sample_path = True
        if isinstance(exchange_timestamp, datetime):
            second = int(exchange_timestamp.timestamp())
            sample_path = second != self._last_print_second
            self._last_print_second = second
```

change

```python
                if self._path_sampler is not None:
                    await self._sample_placement_path(
```

to

```python
                if self._path_sampler is not None and sample_path:
                    await self._sample_placement_path(
```

and in the docstring change `on each throttled print` to `on every trade print`.

Run the test and lint commands: expect all passed and clean. Commit only `orchestrator.py`:

```
fix(signals): cross signal levels on every print

check_signal_levels acted only on the first print of each exchange
second, so a stop touched later in that second was missed: NQ 553
was recorded as a T3 winner after stopping out. Levels are now
crossed on every print. The placement path still samples the first
print of each second, which is the grid the replay mirrors. D573.
```

Report the three commit hashes, the test output of each step, and anything that did not go as
written.

## Mutation matrix

Run by the dispatching session after green, each applied, run with the test command, reverted.

| # | Mutant | Expect |
|---|---|---|
| M1 | Green's `sample_path` block back to the step 1 `return` | the three level tests fail |
| M2 | `sample_path = True` with the second computation removed | the guard fails (5 samples) |
| M3 | Drop `self._last_print_second = second` | the guard fails |
| M4 | `if self._path_sampler is not None:` without `and sample_path` | the guard fails |
| M5 | Restore the once-per-second throttle in `main.py` ahead of the call | survives: the feed loop has no test (recorded above) |
| M6 | `second != self._last_print_second` becomes `==` | the guard fails (3 samples) |
