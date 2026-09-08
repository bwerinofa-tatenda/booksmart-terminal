# HC1b stage 1 implementation brief

You are implementing **stage 1 only** of the heatmap divergence fix. This brief is
self-contained for everything except the nine source edits, which are quoted at
character level in the plan file and must be read from there.

**Branch:** `hc1b-stage1`. **Base:** `ac394216`. This is a throwaway worktree; do not
push, do not merge, do not touch `main`.

---

## 1. The problem, in one paragraph

`BboDivergenceMonitor` sets `FLAG_DIVERGED` when the independent BBO quote disagrees
with the book we rebuilt from MBP, held continuously for a dwell of 100 ms. The flag
means *disagreement at every observation across the dwell*. But the sampler has three
paths that skip a slot without observing the book at all, and on those paths the
monitor is never told anything, so an open episode carries straight across the gap.
Unobserved time then counts toward the dwell, and the flag fires on evidence that was
never collected. This is the dominant false-positive source measured in D532, and the
greying it produces is what the operator reported as making the heatmap hideous.

The fix: give the monitor a way to be told that a slot was skipped, and end the open
episode when it is. It costs one dwell after each gap. It must not disable the
detector, and it must not fire on a slot that merely ran **late** but was still
observed.

---

## 2. Rules that bind you and are not negotiable

1. **Red before green, and the red test is its own commit.** Commit the failing tests
   alone, so the red state is in git history. Then the source edits that turn them
   green. Two commits, in that order.
2. **Do not touch any file not named in this brief.** In particular
   `src/booksmart/heatmap/divergence.py` is open for **one added method and one added
   counter** and for nothing else. Do not alter `check()`, `_counters_rising()`,
   `_end_episode()`, `_comparable()`, the constructor, or the module docstring.
3. **Comment budget**, enforced by `scripts/comment_budget.py` on the pre-commit hook:
   3 consecutive comment lines, 15-line docstrings, and past 10 net added comment lines
   a diff caps at 50% comment share. The hook will refuse the commit, so stay inside it
   rather than discovering it at commit time.
4. **No emoji in any code file or any commit message.**
5. **Commit messages** follow Chris Beams: subject at 72 characters, the summary after
   the `type(scope):` prefix at 50, lowercase after the prefix, blank line before the
   body, no trailing period, body wrapped at 72, **no em dash**, no AI attribution
   footer. A `commit-msg` hook enforces the mechanical half.
6. **If any edit's quoted current text is not found exactly, STOP and report it.** Do
   not search for something similar and do not adapt. A near-match means the tree moved
   and this brief is stale, which is a fact I need rather than a problem for you to
   route around.

---

## 3. Environment

Run everything from **PowerShell**, not bash. The Bash tool silently no-ops
intermittently on this host, and its failure direction is a false clean.

```powershell
$env:PYTHONPATH="src"
python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

`PYTHONPATH=src` is **mandatory**: the editable install resolves `booksmart` to a
sibling repo, so without it you are testing another tree. `--no-cache` is
**load-bearing**: ruff's cache is keyed on mtime and without this flag it reports clean
on a tree that is not.

The baseline on `ac394216` is **7776 passed, 1 skipped, 26 deselected** and **ruff
clean**. Anything else failing at the start is not yours; stop and report it.

While iterating, the fast loop is:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/heatmap/test_divergence.py tests/heatmap/test_sampler.py -q
```

---

## 4. Commit 1: the red tests

Six tests. Two go in `tests/heatmap/test_divergence.py`, four in
`tests/heatmap/test_sampler.py`. **Reuse the helpers that already exist in each file.
Do not write new fixtures, new clocks or new stub books.** Both files already import
everything you need.

All six are **small** by the project taxonomy: one process, memory, no socket, no
subprocess, no sleep, no database, no wall clock. Do not add a size marker; the
directory default is small and that is correct here.

### In `tests/heatmap/test_divergence.py`

Existing helpers to reuse: `_Clock` (with `advance_ms`), `_disagreeing_book()`,
`_monitor(book, clock, **kwargs)` which already defaults `dwell_ms=100`, and the
already-imported `FLAG_DIVERGED`.

**T1 `test_a_missed_observation_ends_the_open_episode`.** Open an episode with one
`check()` on a disagreeing book. Call `monitor.observation_missed()`. Advance 100 ms.
Assert `check()` returns **0**, not `FLAG_DIVERGED`, because the dwell was interrupted
by a slot nobody observed. Also assert `monitor.gaps == 1`.

**T2 `test_a_missed_observation_delays_the_flag_rather_than_disabling_it`.** The
positive control for T1, and it is not optional: without it a monitor that never fired
again after any gap would pass T1. Same opening, then `observation_missed()`, then
advance 100 ms and assert 0, then advance a further 100 ms and assert `FLAG_DIVERGED`,
and `monitor.firings == 1`. The fix costs one dwell, not the detector.

### In `tests/heatmap/test_sampler.py`

Existing helpers to reuse: `_StopRun` (a `BaseException` raised from inside an injected
callable to break `run()`'s infinite loop), `_Clock` (whose `sleep` advances `now` and
appends to `slept`, and whose `epoch_ms` tracks `now`), `_sampler(book, **kwargs)`,
`_DivergingBook`, `_CountingBook`, and `decode_column`. `BboDivergenceMonitor` is
already imported at the top of the file.

Three of these tests assert on a **spy** passed as `on_missed_observation`, not on the
monitor. That is deliberate: the spy is the sampler's outbound seam and isolates the
sampler's obligation from the monitor's behaviour, so each test fails for exactly one
site. Use the counter shape the file already uses, `spy = {"n": 0}` with a closure that
increments it, matching `polls = {"n": 0}` in
`test_a_raising_extra_flags_does_not_end_the_run_on_a_skipped_slot`.

**T3 `test_the_re_anchor_tells_the_monitor_the_slot_was_never_observed`.** The site is
`sampler.py`'s `elif delay < -period:` branch. Trigger it with an injected `sleep` that
advances `clock.now` by **far more than it was asked to sleep** (for example
`clock.now += seconds + 1.0`), so the next `delay` is about `-1.0` against a period of
`0.05`. Pass `interval_ms=50`, `monotonic=clock.monotonic`, `sleep=<yours>`, and
**`epoch_ms=clock.epoch_ms`**. That last one is load-bearing and the `_Clock` docstring
says why: a hand-advanced monotonic paired with a frozen wall clock is an incoherent
pair that also trips the resync branch, which would make this test pass for the wrong
reason. With `clock.epoch_ms` the two clocks move together, drift stays near zero, and
only the re-anchor fires. Stop after a handful of sleeps with `_StopRun`. Assert the
spy fired at least once, **and assert `sampler.resyncs == 0`**, which is what proves it
was this site and not the resync one.

**T4 `test_a_resync_tells_the_monitor_the_slot_was_never_observed`.** The site is the
`if abs(drift_ms) >= self._RESYNC_DRIFT_MS:` branch, where `_RESYNC_DRIFT_MS` is
**2000**. Trigger it by making the wall clock and the monotonic clock disagree: let
`sleep` advance `clock.now` by exactly what it was asked, so `delay` never goes below
`-period` and the re-anchor never fires, and pass an `epoch_ms` that **jumps by at
least 2000 ms** after the first slot (a `jump = {"ms": 0}` dict the sleep closure sets
is the simplest way). Assert the spy fired at least once and `sampler.resyncs >= 1`.

**T5 `test_a_failed_slot_tells_the_monitor_the_slot_was_never_observed`.** The site is
the `except Exception:` handler around the slot body. Trigger it with a `live` callback
that raises. Build the sampler the way `_failing_sampler` does, but wire
`on_missed_observation` as well. Assert the spy fired at least once and
`sampler.failed_slots >= 1`.

**T6 `test_a_late_slot_is_not_a_missed_observation`.** This is the regression guard for
the whole design and the most important of the six, so write it carefully. A slot that
fires **late but was still observed** must not be reported as missed, and the flag must
still fire on genuine continuous disagreement. Use a real `BboDivergenceMonitor` over
`_DivergingBook` (whose default `disagreeing` is already `True`), `interval_ms=50`,
`dwell_ms=100`, `epoch_ms=clock.epoch_ms`, wire **both** `extra_flags=monitor.check`
and `on_missed_observation=<spy>`, pass `live=frames.append`, and **omit `live_wanted`
entirely** so the subscriber gate does not skip the sample. Make the injected `sleep`
advance `clock.now` by `seconds + 0.001`, so every slot fires exactly 1 ms late and
`delay` stays positive. Run five slots and stop with `_StopRun`. The observations land
at elapsed 0, 50, 100 and 150 ms, so the dwell is met on the third. Assert the last
frame carries `FLAG_DIVERGED` via `decode_column(...).flags & FLAG_DIVERGED`, assert
the spy fired **zero** times, and assert `sampler.resyncs == 0`.

### Confirm the red is red for the right reason

Before committing, run the six and paste the output. T1 and T2 must fail with
`AttributeError` on `observation_missed`. T3, T4 and T5 must fail on the unexpected
keyword argument `on_missed_observation`. **T6 must PASS already**, because it is a
regression guard against a design that was rejected, not a test of new behaviour. If T6
fails at this point, stop and report it; something about the current loop is not what
this brief assumes.

---

## 5. Commit 2: the source edits

Read `tasks/heatmap-continuity-2026-09-07.md`, section **`## Exact edits for the
implementer`**, subsection **`### Stage 1 edits`**, items **S1-E1 through S1-E9**.
Every one carries its current text and its replacement text verbatim. Apply exactly
those nine.

**Do not apply the `S2-*` items.** Stage 2 is a separate package and is not in this
brief.

Anchor on the quoted text, not on the line numbers in the plan, which have drifted
before. S1-E10 is a note saying an import is already present and needs no edit; obey it
and add no import.

Three files are touched: `src/booksmart/heatmap/divergence.py`,
`src/booksmart/heatmap/sampler.py`, `src/booksmart/main.py`. Nothing else.

---

## 6. Mutation passes

`pin-the-defect` binds. After green, apply each mutant, confirm the named test is what
fails, then revert the mutant. Report the result as a table.

For the mutation passes run the two heatmap files only, which take about a second:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/heatmap/test_divergence.py tests/heatmap/test_sampler.py -q
```

The full suite runs once at the end, in section 7. Do not run it per mutant.

| # | Mutant | Must fail |
|---|---|---|
| 1 | Replace the body of `observation_missed` with `pass` | T1 |
| 2 | Remove the call at the re-anchor site only | T3, and only T3 |
| 3 | Remove the call at the resync site only | T4, and only T4 |
| 4 | Remove the call at the failed-slot site only | T5, and only T5 |
| 5 | Force `check()` to `return 0` unconditionally | `test_a_disagreement_held_past_the_dwell_sets_diverged` |
| 6 | Add a `self._missed_observation()` call on the normal fall-through path, so a merely late slot reports as missed | T6 |

Mutant 5 is the anti-silence guard and it matters: a `check()` that always returns 0
makes T1 **pass**, because T1 asserts the detector does not fire. Without mutant 5
nothing in this set would catch a fix that simply switched the detector off. Mutant 6
is the guard for the design itself.

If a mutant survives, that is a finding, not a nuisance. Report it rather than adding a
test to paper over it.

---

## 7. Gates and the report

Both gates, full output pasted:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

The suite must be **7776 + 6 = 7782 passed**, 1 skipped, 26 deselected. A different
number is a fact to report, not to reconcile silently.

Then report, in this order: the two commit shas, the red output before the fix, the
green output after, the mutation table, both gate outputs, and anything you had to
deviate from in this brief with the reason.

---

## 8. Stop conditions

Stop and report rather than working around any of these:

- A quoted anchor is not found exactly.
- A test was already failing before you started.
- T6 fails before the source edits are applied.
- A mutant survives.
- The fix appears to need a change to `check()`, `_end_episode()`, `_comparable()` or
  the `BboDivergenceMonitor` constructor.
- The fix appears to need a file not named in section 5.
- Anything makes you want to touch `.env.prod`, `config/`, `skills/`, `frontend/dist`,
  `deploy/`, or run a deploy. None of those are in scope and several are live
  production paths.
- Do not commit `opencode.json` if one is present in the worktree root.
