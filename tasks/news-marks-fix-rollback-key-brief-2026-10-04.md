# Brief: save a posted key under its late time too

One fix from the code review of the news fix (`docs/news-marks-fix-code-review-2026-10-04.md`,
finding 1), plus one docstring line from finding 4. Three commits on the branch `news-marks-fix`.

## Where you work

- Worktree: `D:\bs-worktrees\bs-news-marks`, branch `news-marks-fix`, tip `a0c75e79`, status clean.
- Shell: PowerShell. Start every command with `Set-Location "D:\bs-worktrees\bs-news-marks"` and
  set `$env:PYTHONPATH="src"` before any pytest.
- You may edit two files and no others: `tests/test_calendar_posted_state.py` and
  `src/booksmart/news/calendar.py`.
- The worktree is outside your working directory, so `Read` a file before you `Edit` it.
- The host is short of memory. Run only the commands this brief names.

## Why

`_load_state` gives every posted key that the old image saved a true-time twin, and keeps the late
key, so a release posted before the deploy is silent on both images. `mark_actual_posted` does not
do the reverse. A release the fixed image posts is saved under its true-time key alone. After an
image rollback the old image builds the key four hours later (five in winter), does not find it,
and posts the actual to Telegram a second time.

## Decisions already taken

1. The fix is in `mark_actual_posted`: it saves the late twin beside the true key.
2. A new helper, `_late_time_key`, is the inverse of `_true_time_key`. It builds the key the way
   the old parse did: the wall time read as New York time and converted to UTC.
3. A key with no time, or a key that is not three parts, comes back unchanged, so adding it again
   changes nothing.
4. The test asserts on the saved state file, because the file is what the old image reads.
5. `_load_state`, `_true_time_key`, `is_actual_posted` and the 5,000-key bound do not change.

## Step 1: the red test, committed alone

File: `tests/test_calendar_posted_state.py`.

Edit 1a. Find this text (it matches once):

```python
from pathlib import Path

from booksmart.news.calendar import EconomicCalendar
```

Replace it with:

```python
from pathlib import Path

import pytest

from booksmart.news.calendar import EconomicCalendar
```

Edit 1b. Add this method at the end of the file. It belongs to the class
`TestPostedActualsFollowTheTimeFix`, so it keeps the four-space indent, and one blank line
separates it from the method above it.

```python
    @pytest.mark.parametrize(
        ("day", "hhmm", "name", "country", "late_key"),
        [
            pytest.param(
                "2026-10-07",
                "18:00",
                "FOMC Meeting Minutes",
                "USD",
                "2026-10-07|22:00|USD|fomc meeting minutes",
                id="summer-four-hours",
            ),
            pytest.param(
                "2026-02-19",
                "13:30",
                "Unemployment Claims",
                "USD",
                "2026-02-19|18:30|USD|unemployment claims",
                id="winter-five-hours",
            ),
            pytest.param(
                "2026-09-17",
                "22:30",
                "Late Evening Release",
                "JPY",
                "2026-09-18|02:30|JPY|late evening release",
                id="late-key-on-the-next-day",
            ),
        ],
    )
    def test_an_actual_posted_after_the_fix_is_saved_under_both_times(
        self, tmp_path, day, hhmm, name, country, late_key
    ):
        path = _state_file(tmp_path, [])
        cal = EconomicCalendar(state_file=str(path))

        assert cal.mark_actual_posted(_release(day, hhmm, name, country))

        saved = json.loads(path.read_text(encoding="utf-8"))["actual_posted_keys"]
        true_key = f"{day}|{hhmm}|{country}|{name.lower()}"
        assert late_key in saved, (
            f"a rolled-back image looks {name} up under {late_key} and would post it again; "
            f"the saved file holds {saved}"
        )
        assert true_key in saved, (
            f"this image looks {name} up under {true_key} and would post it again; "
            f"the saved file holds {saved}"
        )
```

Verify the red state:

```powershell
python -m pytest tests/test_calendar_posted_state.py -q
```

Expected: `3 failed, 6 passed`. Each of the three failures is the first assert of the new test,
with the message that starts "a rolled-back image looks". If the count or the reason differs, stop.

Then:

```powershell
python -m ruff check --no-cache tests/test_calendar_posted_state.py
```

Expected: `All checks passed!`

Commit the test file alone. The message is already written and gated:

```powershell
git commit --only -F "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\nm-rk-red-msg.txt" -- tests/test_calendar_posted_state.py
```

## Step 2: the fix

File: `src/booksmart/news/calendar.py`.

Edit 2a, in `mark_actual_posted`. Find this text (it matches once):

```python
        self._actual_posted_keys.add(key)
        # Keep latest entries bounded.
```

Replace it with:

```python
        self._actual_posted_keys.add(key)
        # A rolled-back image looks the release up under its late time (D625).
        self._actual_posted_keys.add(self._late_time_key(key))
        # Keep latest entries bounded.
```

Edit 2b. Find this line (it matches once):

```python
    def _load_state(self) -> None:
```

Put this method directly above it, with one blank line between the two:

```python
    @classmethod
    def _late_time_key(cls, true_key: str) -> str:
        """A posted key written under the UTC parse, as the old parse builds it."""
        parts = true_key.split("|", 2)
        if len(parts) != 3:
            return true_key
        try:
            true = datetime.fromisoformat(f"{parts[0]}T{parts[1]}").replace(tzinfo=cls._ET)
        except ValueError:
            return true_key
        late = true.astimezone(timezone.utc)
        return f"{late.date().isoformat()}|{late.strftime('%H:%M')}|{parts[2]}"
```

Verify:

```powershell
python -m pytest tests/test_calendar_posted_state.py -q
```

Expected: `9 passed`.

```powershell
python -m pytest tests/test_economic_calendar.py tests/test_calendar_actual_capture.py tests/test_wp10_fix_c_esnq.py -q
```

Expected: `103 passed`, the count at `a0c75e79`.

```powershell
python -m ruff check --no-cache src/booksmart/news/calendar.py tests/test_calendar_posted_state.py
```

Expected: `All checks passed!`

Commit:

```powershell
git commit --only -F "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\nm-rk-green-msg.txt" -- src/booksmart/news/calendar.py
```

## Step 3: one docstring line

File: `src/booksmart/news/calendar.py`, in `sweep_actuals_for_day`. Find this line (it matches once):

```python
        """Check, once each, the day's events that are due and hold no actual.
```

Replace it with:

```python
        """Start a polling check for each of the day's events that is due and holds no actual.
```

Run the two pytest commands of step 2 again. Expected: `9 passed` and `103 passed`. Then commit:

```powershell
git commit --only -F "C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\nm-rk-doc-msg.txt" -- src/booksmart/news/calendar.py
```

## Step 4: the mutants

Run these only after step 3 is committed, so that a revert can't delete the fix. For each mutant:

1. Make the edit in `src/booksmart/news/calendar.py`.
2. Run `python -m pytest tests/test_calendar_posted_state.py -q`.
3. Copy the summary line into the report, with the ids of the failed tests.
4. Revert with `git checkout -- src/booksmart/news/calendar.py`.
5. Confirm that `git status --porcelain` prints nothing.

| Mutant | Edit | Expected |
|---|---|---|
| LK1 | In `mark_actual_posted`, delete the line `self._actual_posted_keys.add(self._late_time_key(key))` | 3 failed, on the late-key assert |
| LK2 | In `_late_time_key`, change `.replace(tzinfo=cls._ET)` to `.replace(tzinfo=timezone(timedelta(hours=-4)))` | 1 failed: `winter-five-hours` |
| LK3 | The same edit with `hours=-5` | 2 failed: `summer-four-hours` and `late-key-on-the-next-day` |
| LK4 | In `mark_actual_posted`, change `self._late_time_key(key)` to `self._true_time_key(key)` | 3 failed |
| LK5 | In `_late_time_key`, change `f"{late.date().isoformat()}|` to `f"{parts[0]}|` | 1 failed: `late-key-on-the-next-day` |
| LK6 | In `mark_actual_posted`, delete the line `self._actual_posted_keys.add(key)` | 3 failed, on the true-key assert |
| LK7 | In `mark_actual_posted`, move the comment and the late-twin line to just after `self._save_state()` | 3 failed, on the late-key assert |

A mutant that the new test does not kill is a finding. Report it as it is and change nothing.

## What you do not do

- No edit outside the two files. No change to `_load_state`, `_true_time_key`, `is_actual_posted`,
  the 5,000-key bound, or the check and sweep logic.
- No full pytest run, no frontend command, no build, no Docker command, no deploy.
- No request to the calendar feed's host or to a release page.
- No `git push`, `git stash`, `git clean`, `git reset`, or `--no-verify`. No merge.
- Nothing under `frontend\node_modules`: it is a junction into another tree.
- No attribution line of any kind in a commit message. Use the three message files as they are.

## When to stop

Stop, change nothing more, and report what you saw if:

- a find text matches a different number of times than this brief states;
- a test count differs from the count this brief states;
- a commit hook refuses a commit for a reason you can't fix inside the two files.

## The report

Write it to
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\tasks\news-marks-fix-rollback-key-report-2026-10-04.md`.
Keep it short:

1. A table with one row per step: the command, the summary line it printed, and the commit sha.
2. The mutant table, with the summary line and the failed test ids for each of LK1 to LK7.
3. The output of `git log --oneline -4` and of `git status --porcelain` at the end.
4. Anything that differed from this brief.
