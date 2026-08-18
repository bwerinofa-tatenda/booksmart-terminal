# Roll gate phase 3 - adversarial review

```
STATUS: complete
LAST UPDATED: eleven findings written with their verification, including the late
  bar-feed ordering major found on a re-read of main.py:6314-6321. Refuted list,
  open questions and verdict written. Nothing outstanding.
CHECKED (and clean): see "What came back clean" below - it is a real result, not
  filler, and a resuming run should not re-open those files.
CONFIRMED: 3 major, 8 minor. Cull 16 raw -> 11 verified, 5 refuted.
OUTSTANDING: nothing in the findings. The one thing I could NOT do is run anything -
  the Bash tool is dead in this session (see "Environment limitation"), so the
  mutation analysis behind the two test majors is by reading rather than by applying
  the mutant. Both are settleable in minutes with the commands given under each.
```

## Environment limitation (recorded first, because it bounds every claim below)

The `Bash` tool returned empty output for every command in this session, including a bare
`echo`, both sandboxed and with `dangerouslyDisableSandbox`. So in this run I could **not**:

- run `git show` / `git diff` to read the three commits as commits,
- run `python -m pytest tests/test_roll_gate.py tests/test_roll_gate_scheduling.py`,
- run `ruff`,
- apply a mutant and observe the kill.

Everything below is read from the **working tree** with `Read` and `Grep`. Line numbers are
against the working tree, which for these files should equal `b1021d7`; resolve any citation
that does not line up with `git show b1021d7:<path>`.

A second consequence: **I did not add the `!docs/roll-gate-phase3-review.md` line to
`.gitignore`, and it is not needed.** `.gitignore:144` already carries `!docs/*-review.md`,
under `docs/*` (contents-excluded, not directory-excluded), so this file is already tracked.
I also have no `Edit` tool in this session, and rewriting a 207-line `.gitignore` with `Write`
on a tree two sessions share is exactly the torn-write the repo's own rules warn about. If an
explicit line is wanted for consistency with the other review files, it is a one-line append.

## Subject

Phase 3 of the volume-crossover roll gate. Commits `073e950`, `cf54bbb`, `b1021d7`, plus the
`main.py` roll-gate wiring that landed early inside another session's `7e8bdde`.

Design authority: `docs/gc-roll-volume-crossover-plan-2026-07-23.md` (D1, D2, D3, D4, D5, D8,
D9, D10). Build log: `tasks/gc-roll-gate-2026-08-18.md`.

## Cull

16 raw -> **11 verified** (3 major, 8 minor) -> **5 refuted**.

The gate's own decision logic held up under every input I could construct. All three majors
are in the wiring and the tests around it: two are `pin-the-defect` failures on the two
properties that decide the roll-early direction, and one is an ordering defect in the startup
catch-up.

---

## Findings

### [MAJOR] src/booksmart/main.py:6269 - the startup catch-up fires the roll listener before `bar_feed` is connected, so its bar-feed leg cannot succeed

This is the one I would not ship, and it is in the wiring the brief flagged as landing early
inside `7e8bdde`.

`commit_roll` dispatches `_on_instrument_change`, which at `main.py:2574-2580` calls `await
bar_feed.on_instrument_change(new_sym, exchange)`. That method flushes, clears the series, and
then calls `subscribe` (`feeds/bars/feed.py:332-338`). `subscribe` opens with

```python
if self._nats is None or not self._nats.is_connected:
    raise RuntimeError("Bar feed not connected to NATS")
```

(`feeds/bars/feed.py:116-117`).

`bar_feed.connect()` is called **exactly once in the entire file, at `main.py:6316`** - I
grepped every use, and the five hits are the constructor at `:2427`, the listener's
`on_instrument_change` at `:2576`, and `connect` / `subscribe` / `seed_from_db_and_heal` at
`:6316`, `:6320`, `:6321`. The startup catch-up is at `:6269`, forty-seven lines earlier.

So on a startup roll the sequence is not racy, it is determined: `subscribe` raises,
`seed_from_db_and_heal` at `feed.py:338` is never reached, and the exception is swallowed into
`logger.warning("bars.rollover_failed sym=%s")` at `main.py:2577-2580`. **Every startup roll
logs a bar-feed rollover failure, always.** On its own that is a spurious error on the exact
day an operator is watching the roll, which is the worst day to emit one.

The damaging half is what happens next, and it is a genuine race. `_on_instrument_change` holds
`nonlocal active_instrument` (`main.py:2548`) and rebinds it at `:2608`, at the very end after
three further awaits (`volume_profile_repo.save`, `get_latest`, `_refresh_naked_pocs`). Main
meanwhile reads that same variable at `:6317`:

```python
bars_symbol, _, bars_exchange = active_instrument.partition(":")
```

If the listener has finished, `bars_symbol` is the new contract and the whole thing
self-heals - the spurious warning is all that is left. If the listener is still in flight, main
subscribes the bar feed to the **rolled-off** contract and `seed_from_db_and_heal`s it, and
nothing re-points it afterwards: `heal_current` reuses `self._symbol` (`feed.py:328-330`), and
`_on_instrument_change` only fires again on a *further* roll. The chart and the bar repository
sit on the dead contract for the life of the process while every indicator is on the new one.

I tried to refute the race and could only weaken it. The listener starts during `:6269` and
main's next long await is the replay seed at `:6291`, so the listener normally wins by a wide
margin. What keeps it alive is that the listener's three remaining awaits are database round
trips contending with the replay seed for the same connection pool, and the seed is heavy
enough to have its own `seed_timeout_seconds`. A listener starved on the pool for the whole
seed loses. Call it unlikely but not negligible - and note it fails silently, since the only
trace is a `bars.rollover_failed` warning that is emitted on the healthy path too.

The stated justification for the placement is refuted by the above. `main.py:6264-6268` says
the catch-up runs where it does because "commit_roll fires the change listeners and
`_on_instrument_change` unseeds, resubscribes and resets the indicators exactly as it does for
a roll found mid-session", and concludes "that is the supported path rather than a compromise".
The bar feed is precisely where that equivalence breaks: mid-session it is connected, at
`:6269` it provably is not. The build log's premise check is consistent with this and explains
how it was missed - it verified what runs *before* `:6269` only ("`connect_market_feeds()` runs
BEFORE `run_startup_recovery()`, so the catch-up lands after the subscriptions are up",
`tasks/gc-roll-gate-2026-08-18.md:119-125`). `connect_market_feeds()` brings up the tick feed,
not `bar_feed`.

Fix: move `await run_roll_gate_once(trigger="startup")` from `:6269` to after the bar-feed
block ends at `:6325`. The listener then finds a connected, subscribed feed and does exactly
what it does mid-session - flush, clear, resubscribe to the new contract, reseed - and the
`active_instrument` read at `:6317` happens before any roll can rebind it, so the race is gone
rather than narrowed. It also closes the seed-concurrency minor below, since the seed would
then complete before the roll rather than beside it. Keep the D5 comment, but replace its last
sentence with the reason for the new position.

Worth one regression test, because nothing currently covers the startup path at all: assert
that a `run_roll_gate_once(trigger="startup")` which commits a roll leaves `bar_feed._symbol`
equal to the new contract.

---

### [MAJOR] tests/test_roll_gate.py:97 - D4's union rule has no guard that any mutation would kill

`test_a_candidate_missing_one_session_counts_as_zero_there` is the only test that claims to pin
the union half of D4 ("a missing candidate bar is zero, not a skipped session"). It cannot pin
it, because its data trips a different guard first.

```python
def test_a_candidate_missing_one_session_counts_as_zero_there():
    """The union cuts both ways: a missing candidate bar is zero, not a skipped session."""
    assert crossover_confirmed({D1: 100, D2: 100}, {D1: 200}, today=TODAY) is False
```

Mutate `roll_gate.py:72` from

```python
settled = sorted(d for d in set(confirmed) | set(candidate) if d < today)
```

to `set(candidate)` alone - the natural wrong reading, and the one that changes behaviour in
the roll-EARLY direction - and walk every guard in the file:

| test | union | candidate-only | verdict |
|---|---|---|---|
| `..._two_higher_settled_sessions_confirm...` | True | True | survives |
| `..._an_equal_session_does_not_confirm` | False | False | survives |
| `..._one_down_session_breaks...` | False | False | survives |
| `..._a_single_settled_session_is_not_enough` | False | False (count floor) | survives |
| `..._todays_session_is_excluded...` | False | False | survives |
| `..._a_confirmed_contract_with_no_bars...` | True | True | survives |
| `..._a_candidate_missing_one_session...` | False | **False (count floor)** | survives |
| `..._the_session_count_is_configurable...` | False | False | survives |
| `..._only_the_newest_sessions_are_read` | True | True | survives |

The row that matters: the candidate map is `{D1: 200}`, one date, so the mutant's `settled` is
`[D1]`, `len(settled) < 2` is true, and it returns False through the floor without ever
reaching the comparison the test is named for. Every `RollGate` test uses a fetcher whose two
symbols carry the same set of dates, so none of them discriminates either. **All 32 guards pass
against the mutant.**

Why it matters rather than being a tidiness point: the behaviour the mutant introduces is a
spurious roll. Confirmed `{D3:100, D2:100, D1:100}`, candidate `{D3:200, D1:200}` - the
candidate simply did not trade on D2. The union reads D2 as a candidate loss and refuses;
candidate-only skips D2 entirely, compares D3 and D1, and **rolls**. That is the product moving
onto a contract that missed a whole session.

This is the identical trap the author diagnosed and fixed one test earlier. R3 in the build log
(`tasks/gc-roll-gate-2026-08-18.md:129-132`) records that the today-exclusion guard "passed for
the wrong reason ... through the session-count floor rather than through exclusion", and
`test_todays_session_is_excluded_however_large_it_is` carries a five-line docstring explaining
that a third session was needed to get past the floor. The very next test in the file falls
into the same hole and no third session was added.

Fix: give it three sessions so the floor cannot answer. With the file's own constants
(`D1 = 2026-08-17`, `D2 = 2026-08-14`, `D3 = 2026-08-13`, `TODAY = 2026-08-18`):

```python
def test_a_candidate_missing_one_session_counts_as_zero_there():
    assert crossover_confirmed(
        {D3: 100, D2: 100, D1: 100}, {D3: 200, D1: 200}, today=TODAY
    ) is False
```

Union: settled `[D3, D2, D1]`, last two `[D2, D1]`, D2 gives `0 > 100` -> False. Candidate-only
mutant: settled `[D3, D1]`, both compare 200 > 100 -> True -> the assertion fails and the
mutant dies. Verify by applying the mutant to `:72`, running
`PYTHONPATH=src python -m pytest tests/test_roll_gate.py -q`, and confirming green today and
red after the change.

---

### [MAJOR] tests/test_roll_gate.py:201 - `_daily_volume`'s None-versus-empty distinction is unguarded, because the fake can only fail both symbols at once

`roll_gate.py:175-183` makes the None-versus-empty-map distinction the central safety property
of the whole module: an empty map is a real answer that **can confirm a roll**, and None is a
fetch that must not. Two tests exist for it, `test_a_failing_fetch_is_a_no_op...` and
`test_an_incomplete_status_is_a_no_op`, and neither can pin it.

`_FakeFetcher.__init__` takes a single `status` and a single `boom` and applies them to every
symbol (`tests/test_roll_gate.py:204-218`). So both tests fail both fetches. Now mutate both
`return None` arms of `_daily_volume` (`roll_gate.py:194` and `:201`) to `return {}`:

- `test_a_failing_fetch...`: confirmed `{}`, candidate `{}` -> `settled == []` -> the count
  floor returns False -> no roll, `store.saved == []`. **Passes.**
- `test_an_incomplete_status...`: same shape. **Passes.**
- Every other test uses `status="complete"` and never reaches the arm. **Passes.**

So the mutant that deletes the entire safety property is green on all 32 guards.

The behaviour it introduces is the catastrophic one, and it needs no exotic input: the two
fetches are separate HISTORY_PLANT round trips issued back to back, and the **confirmed
contract is fetched first** (`roll_gate.py:142`), so it is the one that eats a busy plant, a
`timeout`, or an `error`. Under the mutant, confirmed comes back `{}` while the candidate comes
back healthy and non-zero, and `crossover_confirmed({}, {...})` is exactly the case
`test_a_confirmed_contract_with_no_bars_counts_as_zero` pins as **True**. The gate rolls the
product onto the next month because its own bar fetch timed out.

The code is correct here. What is missing is any test that drives the asymmetric outcome, and
asymmetric is the only shape in which this property does anything.

Fix: make the fake's status per-symbol and add one guard.

```python
async def test_an_unusable_confirmed_fetch_never_rolls_on_the_candidate_alone():
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    # confirmed times out, candidate answers cleanly and higher
    fetcher = _PerSymbolStatusFetcher(
        {"GCV6": ({}, "timeout"), candidate: ({D1: 200, D2: 200}, "complete")}
    )
    store = _FakeStore()
    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) is None
    assert provider.last_instrument == "GCV6:COMEX"
    assert store.saved == []
```

That guard also kills the ordering: it fails if the confirmed-side early return at
`roll_gate.py:143-144` is removed, since the candidate fetch would then still be issued and the
comparison would still confirm.

---

### [MINOR] src/booksmart/core/roll_gate.py:175-183 - the docstring promises truncation detection that is inert at this call site

The docstring says None covers "a fetch that failed **or came back truncated**", and names the
consequence: "A truncated replay under-reports volume, and under-reported volume on the
confirmed contract rolls early, which is the failure this gate exists to prevent."

Measured against the producer:

- The bridge does emit a `truncated` status, and it is correctly excluded by
  `_USABLE_STATUSES`. But `HistoryPlantClient.DeriveReplayStatus`
  (`services/rithmic-bridge/src/Rithmic/HistoryPlantClient.cs:282-289`) returns `truncated`
  **only** when `barCount` equals the 5000 or 10000 server cap. A ten-calendar-day daily-bar
  fetch returns about seven bars, so that status is unreachable from here. The protection the
  docstring claims exists for a case that cannot occur at this call site.
- The short read that *can* occur here is a bar lost between the bridge's publish and the
  Python collector: `_decode_bar` silently returns None on a bad payload or `ssboe <= 0`
  (`feeds/historical.py:79`, `:91`), and `_fetch_once` waits a fixed `await
  asyncio.sleep(0.2)` for bars still in flight when the status lands (`:271`) - bars and status
  go to different subjects, so nothing orders them. A tail lost to that grace period drops the
  **newest** dates, which are precisely the ones `settled[-sessions:]` compares.
- The bridge already publishes the count and Python already ignores it. `bar_count` is on the
  status payload (`services/rithmic-bridge/src/Nats/NatsPublisher.cs:459-460`) and
  `_daily_volume` never compares it to `len(bars)`.

Refutation I applied to my own finding, which is why this is minor and not major: with
`sessions=2` a single lost bar is not enough - two of the last two settled dates must both be
missing on the confirmed side. Random loss of two specific messages out of about seven is
remote. The correlated tail-drop above is the only mechanism that would take them together, and
it is speculative.

Fix, one comparison in `_daily_volume` after the status check:

```python
expected = status.get("bar_count")
if isinstance(expected, int) and len(bars) != expected:
    logger.warning("roll_gate.fetch_short symbol=%s got=%d want=%d", symbol, len(bars), expected)
    return None
```

Alternatively delete the truncation clause from the docstring so it stops asserting a guarantee
the code does not give.

---

### [MINOR] src/booksmart/main.py:4683 - a malformed `ROLL_CONFIRM_SESSIONS` crash-loops the product, and it crashes late

```python
sessions = int(os.getenv("ROLL_CONFIRM_SESSIONS", str(DEFAULT_CONFIRM_SESSIONS)))
```

sits at `:4683`, **outside** the `try` that starts at `:4685`. `os.getenv` returns `""` for a
key present but empty, so the very ordinary `.env.prod` line `ROLL_CONFIRM_SESSIONS=` (the
usual way an operator neutralises a knob) gives `int("")` -> `ValueError`.

On the cron path APScheduler catches it. On the startup path it propagates out of
`run_roll_gate_once` to `main.py:6269`, which has no enclosing `try` - the next same-level `try`
in `main()` is at `:6290`, after the call. So the process dies **after** `monitoring.start()`,
`ws_server.start()`, `scheduler.start()`, `connect_market_feeds()` and `run_startup_recovery()`
have all run, and a watchdog restarts it into the same failure.

That is the same shape the build log records as the incident it had just repaired: "A boot off
`HEAD` raises `ModuleNotFoundError` **after** `ws_server.start()` and `scheduler.start()` have
already run" (`tasks/gc-roll-gate-2026-08-18.md:180-183`).

The build log's justification is accurate as far as it goes - `RITHMIC_ROLL_DAYS` is the same
bare `int()` at `active_instrument.py:217`. The difference is when it fires: that one is read
during provider construction, long before anything is serving, so a bad value is a clean
refusal to start. This one is a half-started process.

Fix: move the line inside the existing `try` at `:4685`. One line, no new idiom.

---

### [MINOR] src/booksmart/core/roll_gate.py:42 - `lookback_days` is not coupled to `sessions`, so raising the knob silently disables the gate

`DEFAULT_LOOKBACK_DAYS = 10` and its comment reason explicitly about **two** sessions ("two
settled sessions can span a long weekend and a holiday"). `main.py:4686-4690` passes `sessions`
and never passes `lookback_days`, so the window is fixed at 10 calendar days whatever the knob
says.

Ten calendar days hold about seven settled sessions. Set `ROLL_CONFIRM_SESSIONS=8` and
`len(settled) < sessions` is true on every run forever: the gate returns False, logs nothing at
all (the floor has no log line), and the product silently stops being able to roll. That is the
"rolling late leaves the system on a dying contract" direction, arrived at by setting a
documented knob to a plausible value.

Fix: either derive the window from the count, e.g.
`lookback_days = max(DEFAULT_LOOKBACK_DAYS, sessions * 3)`, or log once when the floor is what
returned False so the condition is visible.

---

### [MINOR] src/booksmart/core/roll_gate.py:76 - the slice's use of `sessions` is unkilled, so the knob is only half-pinned

`test_the_session_count_is_configurable_and_binds` (`tests/test_roll_gate.py:102-105`) passes
`sessions=3` against two dated sessions, so the `len(settled) < sessions` floor answers before
the slice is reached. Mutate `settled[-sessions:]` to a hardcoded `settled[-2:]`, leaving the
floor reading `sessions`, and the whole file stays green: every other guard runs at the default
of 2.

Behaviourally the mutant makes `ROLL_CONFIRM_SESSIONS=3` half-work - it demands three settled
sessions exist but confirms on two of them. That is a weaker gate than the operator asked for,
in the roll-early direction.

Fix: one more assertion in the same test, with three sessions supplied so the slice is what
decides:

```python
three = ({D3: 100, D2: 100, D1: 100}, {D3: 50, D2: 200, D1: 200})
assert crossover_confirmed(*three, today=TODAY, sessions=3) is False
assert crossover_confirmed(*three, today=TODAY, sessions=2) is True
```

The pair also documents the knob, which the current single assertion does not.

---

### [MINOR] src/booksmart/core/roll_gate.py:157-161 - the `rolled is None` branch is justified by something that cannot happen

The comment says committing again "would fire a fresh HELLO to every websocket client and
re-image the recorder scope for a roll that already happened". It would not.
`ActiveInstrumentProvider.commit_roll` short-circuits on `old == new_instrument` and returns
before `_fire_change_listeners_sync` is reached (`core/active_instrument.py:445-447`), so a
second commit of the same instrument fires no listener, no HELLO and no recorder re-image.

What the branch actually prevents is a redundant `active_contract` row write and a misleading
`roll_gate.rolled` log line. Both are worth preventing; neither is what the comment says.

The same wrong justification is repeated as the stated rationale in two test docstrings,
`test_running_twice_rolls_once:358-362` and
`test_a_roll_committed_by_a_concurrent_run_is_not_saved_a_second_time:390-393`. The second is
the more awkward, because it is the test written specifically to prove the branch is not dead
code, and its assertion (`store.saved == []`) is in fact correct while its explanation is not.

Worth fixing rather than shrugging at, for two reasons. A reader who believes the listener
claim will reason that `store.save` could safely be moved above `commit_roll`, since the
listener protection would be "elsewhere". And the HELLO in question does not exist yet at all:
D11 is phase 4 and the build log lists it as not started.

---

### [MINOR] tests/test_roll_gate_scheduling.py:20-23 - the file's docstring names the DST boundary as its hazard and then tests two dates nowhere near it

The docstring says "guarding on the wrong side of the boundary rolls it zero times ... both are
silent, so both are pinned here". They are not both pinned. `SUMMER` is 2026-08-18 and `WINTER`
is 2026-12-15, each months deep inside its regime.

I worked the two transition days by hand against `killzones/scheduler.py:21-42` and the code is
right, which is why this is a coverage finding and not a bug:

- 2026-03-01 is a Sunday, so the second Sunday is 2026-03-08 and `dst_start` is 07:00 UTC that
  day. At 21:15 UTC on 03-08, `_is_dst_active` is True and only the 21:15 job is due. Correct -
  the US is on EDT from 02:00 local that morning.
- 2026-11-01 is a Sunday, so `dst_end` is 06:00 UTC that day. At 21:15 UTC on 11-01,
  `_is_dst_active` is False and only the 22:15 job is due. Correct.

But nothing in the suite would notice an off-by-one week or an inverted comparison at either
edge, which is the one place the two-cron design can fail, and it fails silently in both
directions.

Fix: two more cases in the existing table.

```python
DST_STARTS = datetime(2026, 3, 8, tzinfo=timezone.utc)   # second Sunday in March
DST_ENDS = datetime(2026, 11, 1, tzinfo=timezone.utc)    # first Sunday in November

def test_the_boundary_days_themselves_fire_exactly_once():
    for day, due_hour in ((DST_STARTS, 21), (DST_ENDS, 22)):
        fired = [h for h in (21, 22) if _roll_gate_due(day.replace(hour=h, minute=15))]
        assert fired == [due_hour]
```

---

### [MINOR] src/booksmart/main.py:6269 - the startup catch-up returns mid-roll, so the replay seed's gauges describe a seed that ran beside the roll's resets

The same fire-and-forget dispatch as the major above, in its milder consequence.
`_fire_change_listeners_sync` `loop.create_task(...)`s the listener without awaiting it
(`core/active_instrument.py:600-616`), so `await run_roll_gate_once(trigger="startup")` returns
while `_on_instrument_change` is still working through `svi.reset_session()` at `:2581`,
`volume_profile.reset_session(clear_developing=True)` at `:2592` and the absorption / large
trades resets at `:2601-2603`. Main proceeds straight into `await replay_seeder.seed(...)` at
`:6291`.

I tried hard to make this a major on its own and could not, and the reason is worth recording so
nobody re-raises it: the seeder resolves the instrument dynamically through
`get_active_instrument()` (`backfill/seeder.py:801-812`), so it seeds the **new** contract, for
which there is essentially no stored tape; and it never resets anything, it only feeds trades
(`:290-321`). So whichever way the interleaving lands, the indicators end up cold or nearly
cold, which is the correct post-roll state anyway.

What survives is an observability defect, in the block that exists to prevent exactly this:
`seed.completed`, `seed.replay_rows` and `seed.suites_failed` are published at `:6295-6298` for
a seed that ran concurrently with the roll's resets, so the T6/T22 signature the surrounding
comment teaches you to read (`:6282-6289`) is not reliable on a startup-roll day.

Fix: the same move as the major - relocating the catch-up to after `:6325` puts the seed
strictly before the roll and closes this too.

---

### [MINOR] src/booksmart/core/roll_gate.py:205-207 - `_status_of` guards against a shape its only producer cannot return

```python
@staticmethod
def _status_of(status: Any) -> Any:
    return status.get("status") if isinstance(status, Mapping) else None
```

`HistoricalBarFetcher.fetch_minute_bars` is typed `-> tuple[list[HistoricalBar], dict[str,
Any]]` and returns a `dict` on every one of its three exits (`feeds/historical.py:161`, `:188`,
`:257`). The `isinstance` arm is unreachable in production and untested - every fake in the
suite returns a dict - and it costs a static method, an import of `Mapping` and two call sites
that each re-invoke it (`roll_gate.py:196` and `:199`, so the check runs twice on the failure
path).

The whole of it is `status.get("status")` inline, which is what `orchestrator.py:323` - named in
the constant's own comment as the source this was copied from - actually does.

Not worth a commit on its own; worth folding into whichever of the above is fixed first.

---

## What came back clean

These were attacked and held. A resuming run should not re-open them.

- **`_roll_gate_due` cannot fire twice or zero times on an ordinary day, and the scheduler's
  clock agrees with it.** `main.py:3458` constructs `Scheduler()` with no argument and
  `core/scheduler.py:38` defaults `timezone="UTC"`, so cron `hour=21`/`hour=22` are UTC hours
  and match the `now.hour` read at `main.py:180`. Exactly one of the two conditions can hold.
  The boundary days are worked out under the minor above and the arithmetic is correct.
- **`_status_of` against the real producer.** `_USABLE_STATUSES = {"complete", "empty"}` matches
  `orchestrator.py:323` exactly, and matches the bridge's full status set - `error`, `empty`,
  `truncated`, `complete` from `DeriveReplayStatus`, plus `timeout` and `skipped` fabricated
  Python-side. Every bridge failure path sets `errorMessage` before deriving, so `empty`
  genuinely means "the plant answered with zero bars" rather than "the login failed"
  (`HistoryPlantClient.cs:105-157`). The `empty`-is-a-real-answer premise holds.
- **D4's clock.** `main.py:4691` passes `datetime.now(timezone.utc)` and `roll_gate.py:124`
  takes `now.date()`, which is what D4 requires. `bar.timestamp.date()` as the trade date is the
  same convention `maintain_daily_bars` already writes into `daily_bars`
  (`orchestrator.py:339`), so the gate is not inventing one.
- **`crossover_confirmed`'s safe directions.** Both maps empty, candidate empty, candidate
  missing the newest session, and equal volume all return False. `all()` over a slice of the
  correct length; `sorted` before slicing; `settled[-sessions:]` reads the newest.
- **D10's short-circuit is genuinely before the work.** The override test asserts
  `fetcher.calls == []` rather than only "did not commit", so moving the check below the fetches
  is killed.
- **D2's gate half is discriminated.** `test_the_gate_fetches_the_contract_after_the_confirmed_
  one` primes `GCQ6`, a month behind the calendar, and asserts on the symbols actually fetched.
  Without it a gate that asked the calendar would pass everything else in the file. This one is
  a genuinely good test and the build log is right that it was the gap.
- **The concurrency the `rolled is None` branch is written for is real and reachable.**
  `scheduler.start()` is at `main.py:6258` and the startup catch-up at `:6269`, so a boot that
  crosses 21:15 UTC has the cron job and the catch-up live in the same loop, both suspended in
  their fetches at `roll_gate.py:142` / `:145`. The guard's premise holds even though its stated
  rationale does not (minor above).
- **`_on_instrument_change` does update `main`'s `active_instrument`.** It declares `nonlocal
  active_instrument, active_symbol, last_hilo_recompute` at `main.py:2548`, so the rebinding at
  `:2608` is not a shadowed local. The stale-string reading of the `:6317` defect is wrong; what
  survives is the ordering race described in the major.
- **`contract_for_symbol` rejects or resolves correctly every symbol this repo produces.** The
  `as_of.year - 1` start is right for the case it names - `GCZ6` on 2027-01-05 resolves to 2026,
  and the ten-year forward scan cannot reach a wrong year for any contract less than a year
  stale. `build_symbol` emits `year % 10`, so the one-digit rule matches its inverse exactly,
  and the leading-zero case (`GCZ06` -> Dec 2026) is the real reason for the length check and is
  parametrized. `startswith` plus `contract_months` rejects a foreign root and an undelivered
  month. ES and NQ are covered by the parametrized gate test.
- **The plan is honoured where it is checkable.** D1 daily-bar volume for both contracts, D2
  candidate from the confirmed contract, D3 strictly-greater in each of N with the knob wired,
  D4 union and strictly-before-today, D5 21:15/22:15 plus one startup catch-up, D8 live-only via
  `isinstance(feed, NatsFeed)`, D9 `commit_roll` as the sole transition, D10 the override first.
  The three extensions past the plan (`contract_for_symbol`, `CONTRACT_SOURCE_CROSSOVER`,
  `lookback_days`) are load-bearing rather than speculative. No silent scope drift found, and
  the two conformance reversions in `b1021d7` (:20 back to :15, and `ROLL_CONFIRM_SESSIONS`
  actually implemented) move toward the plan rather than away.

## Refuted

Recorded rather than deleted, with the reason, so nobody re-derives them.

1. **"`RollGate.run` can raise out of `await self._store.save(...)`, contradicting its own
   docstring."** Refuted. `ContractStateStore.save` catches `Exception` and logs
   `contract_state.save_failed` (`core/contract_state.py:117-127`), so the production store
   never propagates. And a save that is swallowed self-heals: the persisted row keeps the old
   contract, the next boot seeds from it, and the startup catch-up re-runs the same comparison
   over the same settled sessions and commits again.
2. **"The scheduler's cron might be in host-local time, so `_roll_gate_due`'s UTC hour would
   never match and the gate would never fire."** Refuted at `main.py:3458` /
   `core/scheduler.py:38`.
3. **"A startup roll corrupts the retired contract's persisted volume profile, because
   `_on_instrument_change` snapshots `old_sym` out of an object the seeder has meanwhile
   rebuilt."** Refuted twice over. The seeder never resets or rebuilds the profile, it only
   calls `volume_profile.on_trade` (`backfill/seeder.py:315-317`); and
   `VolumeProfileTracker.snapshot` returns None on an empty profile
   (`indicators/volume_profile/tracker.py:356-362`), which `main.py:2586`'s `if snap:` honours.
4. **"`sessions=0` disables the gate."** Refuted, and the truth is the opposite: `settled[-0:]`
   is `settled[0:]`, the whole window, so the gate becomes stricter rather than open. Still a
   surprising value to accept, but it fails safe and I could not build a harm from it.
5. **"The gate can be starved to zero fires in a day by scheduler latency."** Partly true and
   not worth a finding. `misfire_grace_time` is 60 s with `coalesce=True`
   (`core/scheduler.py:41-45`), so a job delayed past a minute is dropped as MISSED rather than
   run into the wrong hour - it costs at most one day, on a gate that is idempotent and re-runs
   the same comparison the next day and on every restart.

## Open questions

- **How long can `_on_instrument_change` actually be starved on the connection pool while the
  replay seed runs?** This is what decides whether the bar-feed major is "a spurious warning" or
  "the chart sits on a dead contract". I could not measure it with Bash dead. It does not change
  the recommendation, because the fix removes the race rather than narrowing it.
- **Is `bars_cfg.enabled` true on all three products?** `bar_feed` is None when it is not
  (`main.py:2427`), and the bar-feed major is inert in that case. Worth one `docker inspect`
  before deciding urgency per product.

## What I verified, and what I could not

Verified by reading the working tree, with the citation given at each finding: every line of
`roll_gate.py`; `contract_for_symbol` and `build_symbol`; the `calendar` property; the
`CONTRACT_SOURCE_CROSSOVER` constant; both test files in full; `main.py` at `:169-194`, `:2427`,
`:2540-2620`, `:3458`, `:4660-4703` and `:6250-6326`; `active_instrument.py` `commit_roll` and
`_fire_change_listeners_sync`; `feeds/bars/feed.py` `subscribe`, `seed_from_db_and_heal`,
`on_instrument_change` and `heal_current`; `feeds/historical.py` `fetch_minute_bars` and
`_fetch_once`; `core/scheduler.py`; `killzones/scheduler.py`;
`backfill/orchestrator.py::maintain_daily_bars`; `backfill/seeder.py` instrument resolution and
trade seeding; `HistoryPlantClient.DeriveReplayStatus` and `NatsPublisher`'s status payload;
`.gitignore`; the plan; the build log.

**Could not run anything.** No `pytest`, no `ruff`, no `git`, no applied mutant - see the
environment limitation at the top. The build log's claim of `5941 passed, 27 skipped` and a
clean ruff is unverified by me, and so is its "17 applied, 17 killed, SURVIVORS none". The two
mutation majors above are exactly the kind of thing that count could not have caught, since both
mutants leave the suite green.

## Verdict

**fix-first.** Three majors, so it does not meet the stated PASS bar of no blocker and no major.

One is a real ordering defect in the wiring (`main.py:6269` fires the roll listener before
`bar_feed.connect()`), and its fix is a single line moved. The other two are `pin-the-defect`
failures on the two properties that decide the roll-early direction, and both are settleable
mechanically in minutes: apply the two named mutants, watch all 32 guards stay green, add the
two guards, watch them go red.

The gate's own decision logic is the strong part of this change and I could not break it. The
plan is followed, the extensions past it are load-bearing, and `crossover_confirmed` is correct
on every input I could construct.

Of the eight minors, the two I would not ship are the `ROLL_CONFIRM_SESSIONS` crash (one line
moved into the existing `try`) and the `rolled is None` comment, since it is the stated
justification for a branch and it is false.

**Recommend `opus-reviewer` at max before the deploy, not before the commit.** Nothing in these
three commits touches a running system - `src/` is not a bind mount and the build log is
explicit that no deploy runs in this task. But the build log also measures that
`RITHMIC_CONTRACT_OVERRIDE` is set only on `booksmart-booksmart-1`, so the deploy that ships
this **arms the gate on ES and NQ with no operator word in front of it**
(`tasks/gc-roll-gate-2026-08-18.md:272-279`). That step is the live trading path by any reading,
and it is the one that deserves the max-tier gate.
