# HC1b stage 1 review-fix brief

Stage 1 shipped and was then reviewed. The review returned **ACCEPT WITH FIXES, no
blockers**: eight findings, of which three are major. Every one of them is an
**evidence** defect rather than a behaviour defect. Stage 1's production code is
correct and stays exactly as it is. What is wrong is that several of the guards
around it do not actually guard, and two comments in the source now assert the
opposite of what the code does.

You are applying seven edits across four files. **No production behaviour changes.**

**Branch:** `hc1b-stage1-fixes`. **Base:** `62772e88`. Throwaway worktree; do not push,
do not merge, do not touch `main`.

The review itself is `docs/hc1b-stage1-phase-review.md` and you may read it, but this
brief is self-contained and where the two differ this brief wins. I have already
resolved every judgement call the review left open; nothing below is a question.

---

## 1. Why these edits, in one paragraph

A test that passes when the thing it guards is broken is worse than no test, because it
buys a false sense that the seam is covered. The review proved that by running mutants
rather than by arguing: wiring the sampler's missed-slot sink to the **wrong method**
survives the entire 7,782-test suite while silently inverting stage 1; a
behaviour-preserving **rename** of one private attribute turns the late-slot control
into a vacuous pass; and that control never reaches the branch it is named for. Each
fix below is therefore paired with the exact mutant it must start killing, and that
mutant is the acceptance criterion. A green suite is not evidence here. A dead mutant
is.

---

## 2. Rules that bind you and are not negotiable

1. **Do not touch any file not named in this brief.** In particular
   `src/booksmart/heatmap/sampler.py` and `src/booksmart/main.py` are **read-only**.
   You will apply mutants to them, but every mutant is reverted from a byte-exact
   backup and the tree is left clean.
2. **`src/booksmart/heatmap/divergence.py` is open for two comment edits and nothing
   else.** Do not alter `check()`, `_counters_rising()`, `observation_missed()`, the
   constructor's code, or any logic anywhere.
3. **Every mutant is applied, run, reverted, and confirmed reverted** with
   `git status --porcelain -- src/ tests/` returning empty. No commit, no stash, no
   `git checkout --` (that last one deletes uncommitted work; the other session shares
   this repository).
4. **Comment budget**, enforced by `scripts/comment_budget.py` on the pre-commit hook:
   3 consecutive comment lines, 15-line docstrings, and past 10 net added comment lines
   a diff caps at 50% comment share. Every replacement below is already inside it. Do
   not add explanatory comments of your own.
5. **No emoji in any code file or any commit message.**
6. **Commit messages** follow Chris Beams: subject at 72 characters, the summary after
   the `type(scope):` prefix at 50, lowercase after the prefix, blank line before the
   body, no trailing period, body wrapped at 72, **no em dash**, no AI attribution
   footer. A `commit-msg` hook enforces the mechanical half. Use `git commit -F <file>`
   with a message file; joined `-m` bodies have been refused by that hook before.
7. **If any edit's quoted current text is not found exactly, STOP and report it.** Do
   not search for something similar and do not adapt. A near-match means the tree moved
   and this brief is stale, which is a fact I need rather than a problem for you to
   route around.

---

## 3. Environment

Run everything from **PowerShell**, not bash. The Bash tool silently no-ops
intermittently on this host, and its failure direction is a false clean: an empty
return from `pytest` or `ruff` looks exactly like a pass. Before trusting any gate,
probe with **both** halves - a side effect written to a **uniquely named** file, and a
stdout read-back whose empty output is impossible, such as `wc -l` on a file that
exists. A landed side-effect file proves execution and says nothing about whether you
can read what a command said.

```powershell
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-hc1b-fixes"
$env:PYTHONPATH = "src"
python -m pytest tests/heatmap -q
python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

`PYTHONPATH=src` is mandatory: the editable install resolves `booksmart` to a sibling
repository, so without it you are testing another tree. `--no-cache` on ruff is
load-bearing; without it the cache is keyed on mtime and returns a stale clean.

PowerShell's working directory resets between calls in some harnesses. Put
`Set-Location` at the front of every command rather than relying on it persisting, and
confirm with `git rev-parse --abbrev-ref HEAD` before believing any test count.

---

## 4. Baseline, to be confirmed before you edit anything

```
python -m pytest tests/heatmap -q     ->  146 passed
python -m pytest tests -q             ->  7782 passed, 1 skipped, 26 deselected
python -m ruff check --no-cache ...   ->  All checks passed!
```

Report these before starting. If they differ, stop.

---

## 5. The seven edits

### E1 - pin which METHOD the missed-slot sink is, not just which object

**File:** `tests/heatmap/test_store_wiring.py`, in
`test_the_divergence_monitor_watches_the_same_book`.

**Current text, exactly one line:**

```python
    assert on_missed.__self__ is monitor, "the callbacks reached different monitors"
```

**Replace with:**

```python
    assert on_missed == monitor.observation_missed, (
        f"the sampler was wired to {on_missed.__func__.__name__}, "
        "not observation_missed"
    )
```

Leave the two lines above it (`on_missed = ...` and `assert on_missed is not None`)
untouched. The `is not None` assertion carries the better failure message for the
deletion case and stays.

**Why.** `__self__` identifies the receiver and says nothing about which bound method
arrived. `monitor.check.__self__ is monitor` is also true, so the seam is half-open.
Bound methods compare equal on `(__self__, __func__)`, so this one assertion subsumes
the receiver check that is there today.

### E1b - the same hole on the flag source, seventy lines up in the same test

**File:** `tests/heatmap/test_store_wiring.py`, same test.

**Current text:**

```python
    extra_flags = sampler_double.instances[0].extra_flags
    assert extra_flags is not None, "the sampler was built with no flag source"
    monitor = extra_flags.__self__
```

**Replace with:**

```python
    extra_flags = sampler_double.instances[0].extra_flags
    assert extra_flags is not None, "the sampler was built with no flag source"
    monitor = extra_flags.__self__
    assert extra_flags == monitor.check, (
        f"the flag source is {extra_flags.__func__.__name__}, not check"
    )
```

**Why.** The test derives `monitor` from `extra_flags.__self__`, which makes the
receiver check circular: whatever method is wired, its `__self__` is the monitor by
construction. Adding the equality reduces to a check on `__func__`, which is the half
that is missing. This was raised as an open question rather than a finding, on the
argument that the wrong method would crash in production - an argument the review
explicitly did **not** verify. It is one line and it is next to E1, so it is done here.

### E2 - wire T6's spy through the constructor, not through a private attribute

**File:** `tests/heatmap/test_sampler.py`, in
`test_a_late_slot_is_not_a_missed_observation`.

**Current text:**

```python
    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=clock.epoch_ms,
        extra_flags=monitor.check,
    )
    sampler._on_missed_observation = on_missed_observation
```

**Replace with:**

```python
    sampler = _sampler(
        book,
        interval_ms=50,
        monotonic=clock.monotonic,
        sleep=sleep,
        epoch_ms=clock.epoch_ms,
        extra_flags=monitor.check,
        on_missed_observation=on_missed_observation,
    )
```

`_sampler` takes `**kwargs`, so no helper change is needed.

**Why.** A private arrange is permitted, and the reason for this one was sound when the
test was written red, before the constructor argument existed. That reason expired when
the source edits landed. What is left is a hazard the constructor route does not have:
this test's load-bearing assertion is the **negative** `spy["n"] == 0`, so if the
private attribute name ever moves, the assignment silently creates a dead attribute,
the spy is never wired, and the negative assertion passes for the wrong reason.

### E3 - make T6 actually reach the branch it is named for

**File:** `tests/heatmap/test_sampler.py`, same test.

The sampler's late-but-taken path is the fall-through reached when
`-period <= delay <= 0`. This test never gets there: its harness advances the clock by
`seconds + 0.001` per sleep expecting overshoot to accumulate, but `delay` is
recomputed each iteration against the absolute grid, so the overshoot self-corrects and
every delay stays positive. Traced values are `0.05, 0.049, 0.049, 0.049, 0.049, 0.049`
against a period of `0.05`. The control written to guard the boundary tests the
interior instead.

**Current text:**

```python
    frames: list[bytes] = []

    with pytest.raises(_StopRun):
        await sampler.run(live=frames.append)
```

**Replace with:**

```python
    frames: list[bytes] = []

    def live(frame: bytes) -> None:
        frames.append(frame)
        if len(frames) == 1:
            # One-off, 1.5 periods: the next slot is late but still taken. A
            # constant jump accumulates instead, because the late branch does
            # not sleep, and it reaches the re-anchor by the third frame.
            clock.now += 0.075

    with pytest.raises(_StopRun):
        await sampler.run(live=live)
```

**And rename the test** so the name states the band it now tests:

```python
async def test_a_late_but_taken_slot_is_not_a_missed_observation() -> None:
```

Everything else in the test stays exactly as it is: the `sleep` harness, `spy["n"] == 0`,
`resyncs == 0`, and the `FLAG_DIVERGED` assertion all still hold.

**Why one-off and not constant.** A constant per-slot overshoot accumulates, because
the merely-late branch does not sleep, so lateness grows every iteration until it
crosses `-period` and the re-anchor fires - which puts you back on the branch T3
already covers. This is the same recipe
`test_a_wakeup_late_by_part_of_a_period_samples_where_it_is_due` already uses in this
file.

### E4 - pin the `_since_ms` guard on the gap counter

**File:** `tests/heatmap/test_divergence.py`. Add this test immediately after
`test_a_missed_observation_delays_the_flag_rather_than_disabling_it`.

```python
def test_a_missed_observation_with_no_open_episode_is_not_a_gap() -> None:
    """gaps counts episodes cut short, not slots skipped.

    Without the guard it becomes a count of skipped slots, which on a 50 ms
    cadence is a different quantity by orders of magnitude.
    """
    monitor = _monitor(_agreeing_book(), _Clock())

    assert monitor.check() == 0
    monitor.observation_missed()

    assert monitor.gaps == 0, "a skip with nothing open cut no episode short"
```

**Why.** Both existing divergence tests call `check()` on a **disagreeing** book before
`observation_missed()`, so an episode is always open and the no-open-episode arm is
never exercised.

### E5 - pin what a gap does to the firing count

**File:** `tests/heatmap/test_divergence.py`. Add this test immediately after E4's.

```python
def test_a_gap_splits_one_event_into_two_counted_firings() -> None:
    """Stage 1 redefined firings: it counted divergence EVENTS and now counts
    observed-contiguous RUNS within one.

    One unbroken disagreement is a single firing normally and two if a slot
    was skipped in the middle. That is intended - the run after the gap is a
    genuinely separate claim about observed time - but nothing else in the
    suite crosses a gap with the counter, and a partial clear that left
    _counted_firing set would silently keep the count at one. D532.
    """
    clock = _Clock()
    monitor = _monitor(_disagreeing_book(), clock)

    assert monitor.check() == 0
    clock.advance_ms(100)
    assert monitor.check() == FLAG_DIVERGED
    assert monitor.firings == 1

    monitor.observation_missed()

    assert monitor.check() == 0
    clock.advance_ms(100)
    assert monitor.check() == FLAG_DIVERGED
    assert monitor.firings == 2, "the run after the gap was not counted"
```

**Why.** `observation_missed()` calls `_end_episode()`, which clears three fields. A
mutant that clears only `_since_ms` leaves `_counted_firing` set, so the second run
never increments the counter - and it survives the whole suite today. The flag itself
is unaffected either way, which is exactly why only a counter assertion can see it.

### E6 - the gap counter's comment claims an observability it does not have

**File:** `src/booksmart/heatmap/divergence.py`, in `__init__`.

**Current text:**

```python
        # Episodes cut short because the sampler never took the slot. Stage 1's
        # control: a flag rate that does not move cannot otherwise be told from
        # a fix that never fired. D532.
```

**Replace with:**

```python
        # Episodes cut short because the sampler never took the slot. Read by
        # tests only: nothing in src reads it, so stage 1 is measured off the
        # heatmap_columns flag rate instead. D532.
```

**Why.** `gaps`, `firings` and `suppressions` are all write-only across the whole of
`src/`, and the monitor is a local that is never returned or registered, so when
`_start_column_sampler` returns the only references left are the two bound methods held
by the sampler. To read `gaps` in production today you would have to attach a debugger.
The counter is worth keeping; the claim that it is a live control is not true, and a
claim in a comment is held to the same evidence bar as a claim anywhere else. Whether
it should become a real gauge is a stage 2 question and is **not** in this brief.

### E7 - two comments now assert the opposite of what the code does

**File:** `src/booksmart/heatmap/divergence.py`.

**Current text, in `__init__`:**

```python
        # Episode-scoped, so one 51 second event counts once. Reset by
        # agreement, which is the only thing that ends an episode.
```

**Replace with:**

```python
        # Episode-scoped, so one 51 second event counts once. Reset by
        # agreement or by a missed observation, either of which ends an
        # episode. D532.
```

**Current text, the whole docstring of `_end_episode`:**

```python
        """Agreement is the only thing that ends one, so it clears all three."""
```

**Replace with:**

```python
        """Agreement or a missed observation ends one, so it clears all three."""
```

**Why.** Neither line was edited by stage 1 and both were falsified by it. Agreement is
no longer the only thing that ends an episode; that is the whole point of the change.

---

## 6. Commits

Two, in this order.

1. **`test(heatmap): pin the seams stage 1 left half-open`** - E1, E1b, E2, E3, E4, E5.
   All test files. Body says what each mutant now dies to.
2. **`docs(heatmap): correct two comments stage 1 falsified`** - E6, E7. Source
   comments only, no logic.

---

## 7. Acceptance, and it is the mutation table

A green suite proves nothing here, because the suite was green before these edits with
every one of these mutants alive. **Six mutants must go from surviving to killed.**
Apply each to a clean tree, run `python -m pytest tests/heatmap -q`, record the result,
revert from a byte-exact backup, and confirm `git status --porcelain -- src/ tests/` is
empty before the next one.

| # | Mutant | Before | Required after |
|---|---|---|---|
| M1 | `main.py`: `on_missed_observation=monitor.observation_missed` -> `monitor.check` | 146 passed | 1 failed, and it is `test_the_divergence_monitor_watches_the_same_book` |
| M11 | `main.py`: `extra_flags=monitor.check` -> `monitor.observation_missed` | 146 passed | 1 failed, same test |
| M10+M9b | in `sampler.py` only, rename `_on_missed_observation` to `_on_missed_obs` at all three occurrences (the store in `__init__`, and the guard and the call in `_missed_observation`), leaving the public constructor parameter alone; **plus** M9b below | 146 passed | 1 failed, and it is the late-but-taken test |
| M9c | `sampler.py`: add an `else: self._missed_observation()` arm to the `if delay > 0 / elif delay < -period` chain, so a merely-late taken slot reports itself as missed | 146 passed | 1 failed, and it is the late-but-taken test |
| M2 | `divergence.py`: dedent `self.gaps += 1` out of `if self._since_ms is not None:` | 146 passed | 1 failed, and it is `test_a_missed_observation_with_no_open_episode_is_not_a_gap` |
| M8 | `divergence.py`: replace `self._end_episode()` in `observation_missed` with `self._since_ms = None` | 146 passed | 1 failed, and it is `test_a_gap_splits_one_event_into_two_counted_firings` |

**M9b**, needed for the M10 row, is `self._missed_observation()` inserted
unconditionally on every taken slot - immediately after the `elif delay < -period:`
block's `continue`, before `slot_ms = first_ms + k * self._interval_ms`. Applied alone
it must still kill the late-but-taken test; that is the positive control proving the
M10 row is measuring the rename and not the mutant.

Do **not** use the mutant `elif delay < -period:` -> `elif delay < 0:`. It kills by
hanging the loop rather than by an assertion, and it is caught by the size timeout at
30 s rather than by any guard.

If a mutant does **not** produce the required result, stop and report it with the exact
output. Do not adjust the test until the mutant dies; a test tuned against a mutant is
the thing this whole exercise exists to prevent.

---

## 8. Report back

1. The three baseline numbers from section 4.
2. The two commit shas and their subjects.
3. The full six-row mutation table with actual results beside the required ones,
   including the failing test name in each row.
4. The M9b-alone positive control.
5. Final `python -m pytest tests -q` and `python -m ruff check --no-cache src scripts
   tests`, with output.
6. `git status --porcelain` at the end, which must show a clean tree.
7. Anything you had to deviate from, and why. A deviation disclosed is a fact I can use.
   A deviation hidden is the one thing that makes the rest of this unusable.
