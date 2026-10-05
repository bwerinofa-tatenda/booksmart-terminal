# Leg L2b report: the replay driver and parity matching

Worktree `bs-vp-upgrade`, branch `vp-upgrade`, started at `bcff6b26`. Plan: `tasks/vp-upgrade-implementation-2026-09-22.md`.

## 1. The shell check

First command run, per the brief:

```
PS C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade> $PSVersionTable.PSVersion.Major
5
```

The shell is PowerShell 5, so the leg ran. The second precondition also held: `git rev-parse --short HEAD`
printed `bcff6b26`, and `git status --short` listed only the briefs and the message files, all untracked.

## 2. The commits

| sha | subject |
| --- | --- |
| `2e506b94` | `test(vp): pin the acceptance replay's driver` |
| `9bc32ca1` | `feat(vp): add the acceptance replay's driver` |

Full shas: `2e506b94353a9c9a3917ed40f06ff7fc88fcf68c`, `9bc32ca1c51e170096f5c4a971e4e154f8507614`.

No mutant survived, so no third commit was written and the `test(vp): kill the ... mutant` form was
not used.

## 3. Verify output

Every command was run from the worktree root in the brief's form, with `PYTHONPATH` unset:
`python -m pytest -o pythonpath=src tests/research/test_acceptance_replay.py -q -p no:cacheprovider`,
and `python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py`.

### Red, before `2e506b94`

The plan's test table has 8 rows and the file collected 31 tests, L2a's 23 plus 8, one per row.

```
.......................FFFFFFFF                                          [100%]
8 failed, 23 passed in 0.54s
```

Every failure is `NotImplementedError` and none is an import error. The 8 names:

```
FAILED tests/research/test_acceptance_replay.py::test_a_run_above_the_prior_high_is_judged_against_the_previous_high
FAILED tests/research/test_acceptance_replay.py::test_a_roll_drops_the_levels_rather_than_carrying_them_across
FAILED tests/research/test_acceptance_replay.py::test_a_minute_is_judged_against_the_value_area_it_closed_on
FAILED tests/research/test_acceptance_replay.py::test_the_detector_resolves_the_run_the_session_arm_rejected
FAILED tests/research/test_acceptance_replay.py::test_a_profile_only_minute_is_counted_and_never_judged
FAILED tests/research/test_acceptance_replay.py::test_cross_check_names_the_arm_whose_events_differ
FAILED tests/research/test_acceptance_replay.py::test_parity_is_a_multiset_over_the_whole_key
FAILED tests/research/test_acceptance_replay.py::test_a_key_one_minute_away_is_a_near_match_and_its_partner_answers_once
```

Each traceback ends at the stub it called, which is the whole of the red module's new behaviour:

```
    def near_matches(
        unmatched_stored: Sequence[EpisodeKey], unmatched_replayed: Sequence[EpisodeKey]
    ) -> int:
>       raise NotImplementedError
E       NotImplementedError

src\booksmart\research\acceptance_replay.py:382: NotImplementedError
```

The eight names above are every name in the file's new tail, and grouping the failure lines gave
`E       NotImplementedError` eight times and nothing else. One earlier attempt at the same red
state failed on `TypeError: cannot unpack non-iterable Print object` instead, because the test's
geometry helper unpacked `minute.prints` as price and volume pairs where `_minute` had already
built `Print` objects. That helper reads `printed.price` and `printed.volume`, and the run quoted
above is after the fix, taken by checking the red module back out of `2e506b94` and restoring it.

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py
All checks passed!
```

### Green, before `9bc32ca1`

```
...............................                                          [100%]
31 passed in 1.43s
```

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py
All checks passed!
```

### After the mutation pass, on the restored tree

```
...............................                                          [100%]
31 passed in 0.31s
```

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py
All checks passed!
```

## 4. The mutation pass

Run after `9bc32ca1` was committed, all five mutants from the plan's lines 760 to 764, each applied
with one `Edit` to the committed module, each followed by the file-scoped pytest, then restored with
`git checkout HEAD -- src/booksmart/research/acceptance_replay.py`. `git diff --stat` printed nothing
after every restore, and `git status --porcelain -- src tests` printed nothing after the last one.

| Mutant | Change | Tests that failed | Verdict |
| --- | --- | --- | --- |
| M1 | `get_state` is read back and the cached value area written again before the arms are fed, as well as after | `test_a_minute_is_judged_against_the_value_area_it_closed_on`, `test_the_detector_resolves_the_run_the_session_arm_rejected` (2 failed, 29 passed) | killed, and by more than the plan predicted |
| M2 | the per-minute drain of arm 0 into the detector is dropped: `result.episodes.extend([])` | `test_the_detector_resolves_the_run_the_session_arm_rejected` (1 failed, 30 passed) | killed, as predicted |
| M3 | the levels are taken from the previous session's snapshot whatever the instrument, and only the detector's rebuild stays keyed on the roll | `test_a_roll_drops_the_levels_rather_than_carrying_them_across` (1 failed, 30 passed) | killed, as predicted |
| M4 | `cross_check` compares lengths only: `if len(expected) == len(published)` | `test_cross_check_names_the_arm_whose_events_differ` (1 failed, 30 passed) | killed, as predicted |
| M5 | `match_parity` blanks the verdict off both inputs before matching, so the key is read without it | `test_parity_is_a_multiset_over_the_whole_key` (1 failed, 30 passed) | killed, as predicted |

**No mutant survived.** No test was changed or weakened to kill one, and no test was added.

M1's second failure is the detector row rather than a second ordering row. Both rows read the
session arm's events on the same fixture, and the mutant removes the run that produces them, so the
detector resolves nothing and `(episode,) = result.episodes` unpacks an empty sequence. The plan
named only the ordering row.

M3 and M5 were built the way the plan's parentheticals ask. M3 is two lines: the plan's row is about
the levels, so the mutant leaves the detector's own rebuild keyed on the roll and drops the
instrument from the levels decision alone. M5 needed the test to carry a second replayed key that
differs from the first only by verdict, so the count under a verdict-blind key is 2 against the
correct 1; the test is `match_parity([a, a, b], [a, c, other_verdict])`.

## 5. Where the code differs from the plan

Read before writing `replay`, as the brief asks. No behaviour deviates; these are the points of
record, and the first is the one a later leg will trip over.

- **`BreakAcceptDetector` is not importable from `booksmart.episodes`.** `src/booksmart/episodes/__init__.py`
  is a one-line docstring, so the driver imports from
  `..episodes.detectors.break_accept` and `EpisodeEvent` from `..episodes.events`. `EpisodeVerdict`
  comes from the same `events` module.
- **`EpisodeEvent.verdict` is an `EpisodeVerdict` enum, and `EpisodeKey.verdict` is a `str`.** The
  key is the plan's own type. `EpisodeVerdict` is a `str` enum, so a row's verdict compares equal to
  the plain string a caller would write, which is what lets the parity helpers take either without
  a conversion at the call site.
- **`reset` takes a second, optional argument.** `BreakAcceptDetector.reset(*, at, new_instrument=None)`
  is keyword-only with a `new_instrument` the replay has no use for, since the driver builds a new
  detector on a roll instead. The plan's call, `reset(at=...)`, is the whole of it.
- **`on_excursion` requires both regime arguments.** The plan supplies `"UNKNOWN"` for each, which is
  what `runner.py:465-466` gets in production from `self.instant_regime` and
  `self.confirmed_regime`. A replay has no SVI reading, so the rows carry the plan's placeholder
  rather than a fabricated one.
- **`publish_sync` schedules onto the running loop, it does not call the handler.** The tracker's
  two publishes go out as tasks, so the collectors are `list.append` (sync, so `EventBus.publish`
  calls them inline) and the plan's `await asyncio.sleep(0)` is what lets them run. One yield is
  enough because the two publishes of a minute are both scheduled before the yield and `publish`
  has no suspension point when every handler is sync.
- **The acceptance event carries the minute's own edge.** `ValueAreaAcceptanceEvent.edge_price` is
  the edge as it stands at the accepting minute, the anchor being `ValueAreaExcursionEvent`'s
  `edge_price`. `_arm_event` takes each off its own event, which is what makes the ACCEPTED equal to
  L2a's, and `cross_check` needs the volume on it as well as the closes, so the plan's "an acceptance
  becomes `ACCEPTED` with `consecutive_closes`" is read as naming the closes and not the edge and
  the volume.
- **`snapshot` returns `None` for a session with no volume** rather than a dict of nulls, which is
  the case `_four_levels` handles by handing back four `None`s.
- **`get_state` applies the participation floor and `snapshot` does not.** With
  `min_occupied_bins=1` both answer from the first bin, so the cached pair and the stored levels
  cannot disagree in these tests for that reason. A replay on a config with a higher floor reads
  `None` from `get_state` while `snapshot` still returns a pair, which the driver passes through
  unchanged.
- **`min_occupied_bins` is the only config lever the plan's test profile moves.** `bin_size` and
  `level_separation` are both 1.0, and the separation would default to the bin width anyway.
  `VolumeProfileConfig`'s other defaults, `value_area_pct` at 0.70 among them, are what the geometry
  assertions were read off, so a change to that default moves the ordering test's second
  precondition.

## 6. Deviations from the plan and the brief

- **`COUNT_RULES` in place of the plan's literal `("minute", "beyond")`.** The arms and
  `cross_check` both iterate it, and L2a's I4 already requires the import rather than a restatement.
  It is the same two strings.
- **The gates are module constants, `_MIN_CLOSES = 2` and `_MIN_VOLUME = 150`.** The plan writes
  2 and 150 twice, in the arms' config and in `cross_check`'s call to `expected_events`. One copy is
  the only way the arms and the check cannot come to judge the same runs by different numbers.
- **The roll and the levels share one predicate.** The plan states both conditions with the same
  test, "the previous session has the same instrument", so `same_contract` decides both whether the
  levels carry over and whether the detector is rebuilt. A roll is one event, and splitting it would
  be the way the two halves came to disagree.
- **`on_bar` is fed for the immediately preceding fed minute**, tracked as `last_fed`, which is the
  reading of the plan's "an earlier minute of this session was fed to the arms" that keeps the
  stamps moving forward: the previous minute's own events were drained at its start plus 59 s, and
  the bar closes 1 s after that. A profile-only minute in between does not move the reference, so
  the heartbeat stays on the bar that actually closed.
- **`TapeMinute.live` is carried and never read.** The plan's surface has it and its step 3 keys
  profile-only on `close is None`, so that is what the driver reads.
- **The red module's imports were narrowed to its signatures.** `EpisodeEvent` and
  `VolumeProfileTracker` arrive in the red commit because `ReplayResult` and `replay`'s annotations
  use them; `EventBus`, `Side`, `TradeEvent`, the two value-area events, `BreakAcceptDetector`,
  `ValueAreaAcceptanceTracker`, `VolumeProfileConfig` and `asyncio` all arrive with the
  implementation, since every body raised and ruff's `F401` would have refused the commit otherwise.
- **`_first_difference` and `_shown` are private.** The plan wants the message to name both events,
  and one of them does not exist when the two lists are of different lengths, so the index and the
  two reads are separate.
- **The near-matches test carries a second assertion.** The plan's row is one stored key against one
  replayed key a minute away, which cannot pin the "using each key at most once" its behaviour
  paragraph states, so the test also asserts `near_matches([b, b], [c]) == 1`.
- **Six fixture helpers, none of them the plan's `_j`.** `_profile`, `_minute`, `_session`,
  `_prior_high_sessions`, `_ordering_sessions` and `_vah_through`, plus the two day constants. The
  plan's `_j` builds a `Judged`, which the driver never takes as input.
- **The prior-high fixture's second session starts an hour after the first.** Its minutes are at
  offsets 60, 61 and 62 from the same base, so the stamps the detector sees run forward across the
  session boundary and `resolve` is never asked to close a row stamped after it. The plan's
  expected values name "session 2 minute 0" and "minute 1", which is the index within the session,
  and that is what the assertions read.
- **The cross-check test mutates the result rather than a fixture**, which is the only reason
  `ReplayResult` is not frozen: the plan's row is "one event removed from
  `events[("pdh", "minute")]`", and the parenthetical for M4 asks for a different event in the same
  place, so the test removes the ACCEPTED and puts a REJECTED of the same length in its index. The
  length-only comparison M4 makes is the one the row cannot catch, which is why the swap is the
  shape of the row.
- **Test row 3 is read as the ordering it is named for.** Its two geometry preconditions are asserted
  against a second `VolumeProfileTracker` fed the same prints, exactly as the plan asks, and the
  prints are not dropped: the run fails without them, which is what M1 showed.

## 7. The tree at the end

Taken after the mutation pass and before this report was committed, which is the only state at which
the report's own commit does not appear in the log.

```
PS> git log --oneline bcff6b26..HEAD
9bc32ca1 feat(vp): add the acceptance replay's driver
2e506b94 test(vp): pin the acceptance replay's driver
```

```
PS> git status --short
?? BRIEF-L1.md
?? BRIEF-L2a.md
?? BRIEF-L2b.md
?? l1-msg-1.txt
?? l1-msg-2.txt
?? l1-msg-3.txt
?? l1-msg-4.txt
```

The untracked files are the three briefs and the four L1 message files, which arrived with the
dispatch and were never mine to commit. This leg's two message files were deleted after their
commits, as the brief asks. Nothing under `src` or `tests` is outstanding.

## What the dispatching session still owes

The full suite. This leg ran only the one test file the brief named, never the whole tree, and never
anything that reads the database.
