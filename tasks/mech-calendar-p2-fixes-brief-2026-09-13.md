# Mech calendar priority 2 fixes: implementer brief for `C3`, `C4` and `C2`

Written 2026-09-13 by c5, the dispatcher, for one Cline leg on `z-ai/glm-5.3-flash` at xhigh.
Findings: `tasks/mech-calendar-step10-11-review-2026-09-13.md` (C3 major, C4 minor, C2 open).
Decisions: `tasks/mech-calendar-plan-2026-09-08.md` DECIDED (xxxiv), (xxxv) and (xxxviii) to (xl).

## What you're doing

Three defects in one function, `_calendar_facts` in `src/booksmart/ai/mech_inputs.py`, each fixed
as its own red commit then green commit. The brief text a trader reads is built from these facts,
and today it can state three false things:

1. **C3.** When the options ledger was polled on an earlier UTC date, every front fact is withheld
   with `front_context_stale`, but the largest block is still reported from the same aged ledger.
   The BLOCK line then names a block that has already terminated.
2. **C4.** `settled` is decided at poll time only. A brief read after the settle, off a ledger
   polled before it, still reports a provisional gamma ratio.
3. **C2.** CBOE blocks carry no settle stamp, so they never read as `settled`. The stored rows
   show the same-day expiry still listed after 16:00 ET, up to 20:15 ET, so an evening brief
   reports a provisional gamma ratio for a block that settled at the 16:00 ET cash close.

You write exactly the code below. Don't redesign it, don't add cases, and don't touch any other
file than the three named in the anti-goals.

## Anti-goals

- Change only `src/booksmart/ai/mech_inputs.py`, `tests/ai/test_mech_inputs.py` and
  `tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`. Nothing else, including this brief.
- No new test file, no new helper module, no refactor of code the steps don't name.
- No full test suite, no docker, no npm, no alembic, no deploy script, no network.
- No mutation pass. The dispatcher runs it after you finish.
- Never run `git add -A`, `git stash`, `git push`, `git commit --no-verify`, `git reset`, or a
  `git checkout` of a branch or a file.
- Any command is killed at 30 seconds. A timeout is a mismatch to report, never a pass.

## Commands

Run every command from the worktree root. They're written to work the same in PowerShell and cmd.

- **TEST**:
  `python -c "import sys; sys.path.insert(0, 'src'); import pytest; sys.exit(pytest.main(['tests/ai/test_mech_inputs.py', '-q', '-p', 'no:cacheprovider']))"`
- **LINT**:
  `python -m ruff check --no-cache src/booksmart/ai/mech_inputs.py tests/ai/test_mech_inputs.py`
- **ORIGIN**:
  `python -c "import sys; sys.path.insert(0, 'src'); import booksmart.ai.mech_inputs as m; print(m.__file__)"`
- **COMMIT** `<n>`: write the message given in the step to `commit-msg.txt` in the worktree root,
  exactly as shown (subject, blank line, body), then run
  `git commit -F commit-msg.txt --only -- <the paths the step names>`.
  The hooks run on commit. If a hook refuses, that's a mismatch: stop and report its output.

## Progress file

`tasks/mech-calendar-p2-fixes-progress-2026-09-13.md` already exists with a STATUS block. After
every step, before that step's commit:

- set `STATUS` to the step just finished and `LAST UPDATED` to the output of
  `git log -1 --format=%cI` taken before the commit (the time is fine to be approximate),
- append to `DONE` one line naming the step, the commit subject, and the TEST summary line,
- set `NEXT` to the next step number and its first action,
- put any mismatch under `OPEN` with the command and its full output.

Every step's commit includes the progress file. After the commit, run `git log --oneline -1` and
write that sha into the DONE line at the start of the next step's progress update. Step 0 has no
code commit of its own; it commits the progress file alone.

## Step 0: preflight

1. `git status --porcelain --branch` prints `## mech-calendar-p2-fixes` first, and no line for a
   tracked file (a line starting with `??` is fine; record it).
2. `git log --oneline -1` ends with `tasks(calendar): brief the priority 2 fix leg`.
3. Write the text `p2fix-probe-4e1d` to `leg-probe.txt` in the worktree root, then read the file
   back. Its content must be exactly that text. Delete `leg-probe.txt`.
4. ORIGIN prints a path that contains `wt-p2fix`. Any other path means the test runs would read
   another tree: stop.
5. TEST prints a summary line with `passed` and no `failed` or `error`. Record the line.
6. LINT prints `All checks passed!`.
7. Update the progress file and commit it:
   `git commit -m "tasks(calendar): record the p2 fix preflight" --only -- tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`

## Step 1: `C3` red

Append this test to the end of `tests/ai/test_mech_inputs.py`, after the last test, with two blank
lines before it:

```python
@pytest.mark.small
@pytest.mark.parametrize(
    ("brief_at", "stale"),
    [(_at(2026, 9, 23, 23, 45), False), (_at(2026, 9, 24, 0, 0), True)],
    ids=["same_utc_date", "after_the_utc_date_rolled"],
)
def test_a_stale_ledger_withholds_its_largest_block_too(brief_at: datetime, stale: bool) -> None:
    quotes = (
        _quote(_at(2026, 9, 24, 17, 30), "OG", open_interest=900, volume=300),
        _quote(_at(2026, 10, 27, 17, 30), "OG", open_interest=100, volume=50),
    )
    ctx = _ledger_ctx(quotes, oi_coverage=0.9, now=_at(2026, 9, 23, 23, 30))
    inputs = _inputs(ctx, GC, brief_at)
    facts = inputs.calendar_facts
    got = (facts.largest is None, facts.largest_unavailable_reason)
    expected = (stale, "front_context_stale" if stale else None)
    assert got == expected, f"GC polled 23:30Z, read {brief_at.isoformat()}: {facts.largest}"
    params = mech_directive.SynthParams(tick_size=0.10, level_grid=2.0)
    digest = mech_directive.synthesize_directive(inputs, params, None).digest_text
    labels = [line.split(":", 1)[0] for line in digest.splitlines()]
    assert ("BLOCK" in labels) is not stale, labels
```

Expected TEST result: exactly one failure,
`test_a_stale_ledger_withholds_its_largest_block_too[after_the_utc_date_rolled]`, failing on the
first assert with `(False, None)` against `(True, 'front_context_stale')`. The `same_utc_date` arm
passes. Any other failure, or this arm failing for another reason, is a mismatch.

LINT prints `All checks passed!`.

COMMIT 1, paths `tests/ai/test_mech_inputs.py tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`:

```text
tests(calendar): pin the largest block to the stale gate

A GC ledger polled at 23:30Z and read after 00:00Z has every front
fact withheld as front_context_stale, yet the largest block is still
reported from it, so the BLOCK line names a block that terminates
today. The rolled arm fails until the fix lands; the same date arm
is the control.
```

## Step 2: `C3` green

In `src/booksmart/ai/mech_inputs.py`, inside `_calendar_facts`, find this exact text:

```python
    as_of = _as_datetime(front.get("as_of"))
    if as_of is not None and as_of.astimezone(timezone.utc).date() != today:
        # Polled on an earlier session date, so its front block and ratios have aged out.
        front_expiration, front_root, front_reason = None, None, _FRONT_STALE
        front = {
            "baseline_unavailable_reason": _FRONT_STALE,
            "gamma_ratio_unavailable_reason": _FRONT_STALE,
        }
    largest, largest_reason = (None, ledger_reason) if ledger_reason else _largest(ledger)
```

and replace it with:

```python
    as_of = _as_datetime(front.get("as_of"))
    largest, largest_reason = (None, ledger_reason) if ledger_reason else _largest(ledger)
    if as_of is not None and as_of.astimezone(timezone.utc).date() != today:
        # Polled on an earlier session date, so every block fact in it has aged out.
        front_expiration, front_root, front_reason = None, None, _FRONT_STALE
        front = {
            "baseline_unavailable_reason": _FRONT_STALE,
            "gamma_ratio_unavailable_reason": _FRONT_STALE,
        }
        largest, largest_reason = None, _FRONT_STALE
```

Expected TEST result: no failures. LINT prints `All checks passed!`.

COMMIT 2, paths `src/booksmart/ai/mech_inputs.py tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`:

```text
fix(calendar): withhold the largest block of a stale ledger

The stale gate now withholds the largest block with the front facts,
because the ledger they come from is the same aged poll.
```

## Step 3: `C4` red

Append this test to the end of `tests/ai/test_mech_inputs.py`, with two blank lines before it:

```python
@pytest.mark.small
@pytest.mark.parametrize(
    ("brief_at", "gamma"),
    [
        (_at(2026, 9, 11, 17, 20), (2.5, None)),
        (_OG2_SETTLES, (None, "settled")),
        (_at(2026, 9, 11, 18), (None, "settled")),
    ],
    ids=["before_the_settle", "at_the_settle", "after_the_settle"],
)
def test_settled_is_decided_again_at_the_brief_clock(
    brief_at: datetime, gamma: tuple[float | None, str | None]
) -> None:
    ctx = _ledger_ctx(_GC_QUOTES, oi_coverage=0.9, now=_at(2026, 9, 11, 17, 15))
    facts = _facts(ctx, GC, brief_at)
    got = (
        facts.front_volume_ratio,
        facts.front_abs_gex_vol_ratio,
        facts.gamma_ratio_unavailable_reason,
    )
    assert got == (1.25, *gamma), f"GC front polled 17:15Z, read at {brief_at.isoformat()}"


@pytest.mark.small
def test_a_read_after_the_settle_keeps_a_reason_the_poll_already_gave() -> None:
    polled_at = _at(2026, 9, 11, 17, 15)
    ledger = build_expiration_ledger(_GC_QUOTES, evaluation_date=polled_at, oi_coverage=0.9)
    front = derive_front_context(ledger, baseline=[], now=polled_at)
    ctx = {"options": {"expiration_ledger": ledger_payload(front)}}
    facts = _facts(ctx, GC, _at(2026, 9, 11, 18))
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == (None, "baseline_sessions_below_floor_0"), "GC polled 17:15Z, read 18:00Z"
```

Expected TEST result: exactly two failures,
`test_settled_is_decided_again_at_the_brief_clock[at_the_settle]` and `[after_the_settle]`, each
with `(1.25, 2.5, None)` against `(1.25, None, 'settled')`. `before_the_settle` passes, and so does
`test_a_read_after_the_settle_keeps_a_reason_the_poll_already_gave`.

LINT prints `All checks passed!`.

COMMIT 3, paths `tests/ai/test_mech_inputs.py tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`:

```text
tests(calendar): pin settled to the brief clock

A GC ledger polled at 17:15Z, before its 17:30Z settle, still reports
a provisional gamma ratio when a brief reads it at or after the
settle. The settle and later arms fail until the fix lands. The
earlier read is a control, and so is a poll whose baseline pool was
already short, since the ledger ranks that reason above settled.
```

## Step 4: `C4` green

In `src/booksmart/ai/mech_inputs.py`, add `SETTLED` as an import. Find:

```python
from booksmart.killzones.scheduler import KillzoneScheduler
from booksmart.signals.bias_tracker import current_price_from_context
```

and replace it with:

```python
from booksmart.killzones.scheduler import KillzoneScheduler
from booksmart.options.expiration_ledger import SETTLED
from booksmart.signals.bias_tracker import current_price_from_context
```

Then, inside `_calendar_facts`, find this exact text (it's what step 2 left):

```python
        largest, largest_reason = None, _FRONT_STALE

    return CalendarFacts(
```

and replace it with:

```python
        largest, largest_reason = None, _FRONT_STALE
    settles_utc = _as_datetime(front.get("settles_utc"))
    settled = settles_utc is not None and now >= settles_utc
    if settled and front.get("gamma_ratio_unavailable_reason") is None:
        # A ratio the poll published is withdrawn once the front settles at the read clock.
        front = {**front, "abs_gex_vol_ratio": None, "gamma_ratio_unavailable_reason": SETTLED}

    return CalendarFacts(
```

Then, in the same function's `return CalendarFacts(...)`, find:

```python
        front_settles_utc=_as_datetime(front.get("settles_utc")),
```

and replace it with:

```python
        front_settles_utc=settles_utc,
```

Expected TEST result: no failures. LINT prints `All checks passed!`.

COMMIT 4, paths `src/booksmart/ai/mech_inputs.py tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`:

```text
fix(calendar): decide settled again when the brief reads

The ledger decides settled against its poll clock, so a gamma ratio
it published before the settle stayed on a brief read after it. The
read now withdraws that ratio as settled. A reason the poll already
gave is kept, since each one already withholds the ratio.
```

## Step 5: `C2` red

Two edits to `tests/ai/test_mech_inputs.py`.

First, move the existing staleness test's fresh read before the cash close, because after step 6
a fresh read at 22:00Z also withholds gamma as settled, and that test is about staleness only.
In `test_a_front_context_from_an_earlier_session_date_is_withheld` and its decorator, find:

```python
    [(_at(2026, 9, 10, 22), False), (_at(2026, 9, 11, 0, 30), True)],
```

replace it with:

```python
    [(_at(2026, 9, 10, 19, 45), False), (_at(2026, 9, 11, 0, 30), True)],
```

and find:

```python
    last_poll = _at(2026, 9, 10, 20, 25)
```

replace it with:

```python
    last_poll = _at(2026, 9, 10, 19, 25)
```

Second, append this to the end of the file, with two blank lines before it:

```python
_EARLY_CLOSE_QUOTES = (_quote(_at(2026, 11, 27, 0), "NDXP", open_interest=0, volume=900),)
_NO_CASH_SESSION = SimpleNamespace(
    market_hours=dataclasses.replace(NQ.market_hours, cash_session=None),
    calendar=NQ.calendar,
)


@pytest.mark.small
@pytest.mark.parametrize(
    ("quotes", "polled_at", "brief_at", "product", "gamma"),
    [
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 19, 30),
            _at(2026, 9, 10, 19, 59),
            NQ,
            (2.5, None),
            id="before_the_cash_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 19, 30),
            _at(2026, 9, 10, 20),
            NQ,
            (None, "settled"),
            id="at_the_cash_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 20, 25),
            _at(2026, 9, 10, 22),
            NQ,
            (None, "settled"),
            id="after_the_cash_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES[1:],
            _at(2026, 9, 11, 0, 15),
            _at(2026, 9, 11, 0, 30),
            NQ,
            (2.5, None),
            id="next_utc_date_before_its_own_close",
        ),
        pytest.param(
            _EARLY_CLOSE_QUOTES,
            _at(2026, 11, 27, 21),
            _at(2026, 11, 27, 23),
            NQ,
            (None, "settled"),
            id="early_close_day_after_the_regular_close",
        ),
        pytest.param(
            _MIDNIGHT_QUOTES,
            _at(2026, 9, 10, 20, 25),
            _at(2026, 9, 10, 22),
            _NO_CASH_SESSION,
            (2.5, None),
            id="product_without_a_cash_session",
        ),
    ],
)
def test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close(
    quotes: tuple[LedgerQuote, ...],
    polled_at: datetime,
    brief_at: datetime,
    product: object,
    gamma: tuple[float | None, str | None],
) -> None:
    ctx = _ledger_ctx(quotes, oi_coverage=0.9, now=polled_at)
    facts = _facts(ctx, product, brief_at)
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == gamma, f"front {facts.front_expiration} read at {brief_at.isoformat()}"
```

Expected TEST result: exactly three failures, all in
`test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close`: `[at_the_cash_close]`,
`[after_the_cash_close]` and `[early_close_day_after_the_regular_close]`, each with `(2.5, None)`
against `(None, 'settled')`. The other three arms pass, and so do both arms of
`test_a_front_context_from_an_earlier_session_date_is_withheld`.

LINT prints `All checks passed!`.

COMMIT 5, paths `tests/ai/test_mech_inputs.py tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`:

```text
tests(calendar): pin a stampless front settling at the close

CBOE blocks carry no settle stamp, and stored ES and NQ chains list
the same day expiry after 16:00 ET, so an evening brief reports a
provisional gamma ratio for a settled block. Three arms fail until
the fix lands. The controls read before the close, on the next UTC
date, and for a product with no cash session. The staleness test
now reads before the close, so it stays about staleness.
```

## Step 6: `C2` green

In `src/booksmart/ai/mech_inputs.py`, inside `_calendar_facts`, find this exact text (it's what
step 4 left):

```python
    settles_utc = _as_datetime(front.get("settles_utc"))
    settled = settles_utc is not None and now >= settles_utc
    if settled and front.get("gamma_ratio_unavailable_reason") is None:
```

and replace it with:

```python
    settles_utc = _as_datetime(front.get("settles_utc"))
    if settles_utc is None:
        # No settle stamp (CBOE): an index option has settled by its ET date's cash close.
        settled = bool(cash) and front_expiration == et.date() and et.time() >= cash[1]
    else:
        settled = now >= settles_utc
    if settled and front.get("gamma_ratio_unavailable_reason") is None:
```

The two lines after it, the comment and the `front = ...` line, stay as step 4 left them.

`cash` and `et` are the locals the function already sets at its top. Don't introduce new ones.

Expected TEST result: no failures. LINT prints `All checks passed!`.

COMMIT 6, paths `src/booksmart/ai/mech_inputs.py tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`:

```text
fix(calendar): settle a stampless front at the cash close

A front block with no settle stamp now reads as settled from the
regular cash close on its own ET date. Index options expiring that
day stop at 16:00 ET, and an early close only brings that forward.
Comparing the ET date keeps the next day's block live after 00:00Z.
```

## Step 7: close

1. Delete `commit-msg.txt`. Then `git status --porcelain` prints no line for a tracked file, and no
   `??` line other than the ones step 0 recorded.
2. TEST prints no failures, LINT prints `All checks passed!`.
3. Set `STATUS` in the progress file to `DONE, all six commits landed on the branch`, append the
   output of `git log --oneline -8` under DONE, set `NEXT` to
   `dispatcher: verify red and green, run the mutation pass, dispatch the review`, and commit:
   `git commit -m "tasks(calendar): close the p2 fix leg" --only -- tasks/mech-calendar-p2-fixes-progress-2026-09-13.md`
4. End the task.
