# Brief: the p2 fix review's findings K3, K4 and K5 (GLM leg, 2026-09-14)

You are the implementer. Every decision is already taken; do not re-derive or widen anything.
Source: `tasks/mech-calendar-p2-fixes-review-2026-09-13.md` (K3 is a minor defect with a measured
fix; K4 and K5 are measured test gaps). No second review will run, so do exactly what is written.

- **Worktree:** `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad\wt-p2fix`
- **Branch:** `mech-calendar-p2-fixes`, base `fdbf900a`. Work only in this worktree.
- **Files you may change:** `src/booksmart/ai/mech_inputs.py` and `tests/ai/test_mech_inputs.py`. Nothing else.

## Rules

1. Use PowerShell. Before any pytest, run `$env:PYTHONPATH="src"` in the same command.
2. **Every command must finish in under 30 seconds.** The only test command you may run is
   `$env:PYTHONPATH="src"; python -m pytest tests/ai/test_mech_inputs.py -q -p no:cacheprovider`
   (about 10 s). Lint: `python -m ruff check --no-cache src/booksmart/ai/mech_inputs.py tests/ai/test_mech_inputs.py`.
   Do not run the full suite, alembic, docker, npm, a deploy, or anything outside this worktree.
3. Commit each step on its own: `git add <exact path>` then `git commit -F <message file>`. Write each
   message file under `$env:TEMP`, never inside the worktree. Never `git add -A` or `git add .`, never
   `--amend`, never `--no-verify`, never push. The hooks run ruff, a comment budget and a commit
   message check; if one refuses, fix the cause and commit again.
4. Make each edit as an exact find and replace. Each find text below occurs exactly once; if it does
   not, STOP and report.
5. If an expected result below does not happen, STOP and report what you saw. Do not change a test
   to make it pass.

## Step 1, red: the settle must win over a lower gamma reason (commit a test only)

In `tests/ai/test_mech_inputs.py`, find:

```python
    assert got == (None, "baseline_sessions_below_floor_0"), "GC polled 17:15Z, read 18:00Z"
```

Replace with:

```python
    assert got == (None, "baseline_sessions_below_floor_0"), "GC polled 17:15Z, read 18:00Z"


_DARK_OG2 = dataclasses.replace(
    _quote(_OG2_SETTLES, "OG2", open_interest=100, volume=0), gex_vol=0.0
)
_DARK_OG = dataclasses.replace(
    _quote(_at(2026, 9, 24, 17, 30), "OG", open_interest=900, volume=0), gex_vol=0.0
)


@pytest.mark.small
@pytest.mark.parametrize(
    ("quotes", "gex_norm", "poll_reason"),
    [
        (_GC_QUOTES, 0.0, "gamma_median_not_positive"),
        ((_DARK_OG2, _GC_QUOTES[1]), 2.0, "front_volume_zero"),
        ((_DARK_OG2, _DARK_OG), 2.0, "chain_volume_zero"),
    ],
    ids=["gamma_median_not_positive", "front_volume_zero", "chain_volume_zero"],
)
def test_a_read_after_the_settle_says_settled_over_a_reason_ranked_below_it(
    quotes: tuple[LedgerQuote, ...], gex_norm: float, poll_reason: str
) -> None:
    polled_at = _at(2026, 9, 11, 17, 15)
    ledger = build_expiration_ledger(quotes, evaluation_date=polled_at, oi_coverage=0.9)
    baseline = [BaselineSession(date(2026, 8, day), 400, gex_norm) for day in range(1, 13)]
    derived = derive_front_context(ledger, baseline=baseline, now=polled_at)
    assert derived.front.gamma_ratio_unavailable_reason == poll_reason, "arrange"
    ctx = {"options": {"expiration_ledger": ledger_payload(derived)}}
    facts = _facts(ctx, GC, _at(2026, 9, 11, 18))
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == (None, "settled"), f"GC polled 17:15Z with {poll_reason}, read 18:00Z"
```

**Expected:** the test command prints `3 failed, 41 passed`. The three failures are the three ids of
the new test, each at its LAST assert with `'<the reason>' != 'settled'`. If any fails at `arrange`,
or any other test fails, STOP.

Commit `tests/ai/test_mech_inputs.py` with this message, exactly:

```
test(calendar): pin the settle over a lower gamma reason

A front whose poll gave gamma_median_not_positive, front_volume_zero
or chain_volume_zero keeps that reason after it settles, because the
read only overrides a missing reason. This arm fails on all three
params until the guard is widened.
```

## Step 2, green: widen the guard (commit the source only)

In `src/booksmart/ai/mech_inputs.py`, find:

```python
from booksmart.options.expiration_ledger import SETTLED
```

Replace with:

```python
from booksmart.options.expiration_ledger import (
    CHAIN_VOLUME_ZERO,
    FRONT_VOLUME_ZERO,
    GAMMA_MEDIAN_NOT_POSITIVE,
    SETTLED,
)
```

Then find:

```python
    if settled and front.get("gamma_ratio_unavailable_reason") is None:
        # A ratio the poll published is withdrawn once the front settles at the read clock.
```

Replace with:

```python
    if settled and front.get("gamma_ratio_unavailable_reason") in (
        None,
        GAMMA_MEDIAN_NOT_POSITIVE,
        CHAIN_VOLUME_ZERO,
        FRONT_VOLUME_ZERO,
    ):
        # A settle at the read clock replaces the poll's ratio or a reason ranked below it.
```

**Expected:** `44 passed`, and ruff on both files prints `All checks passed!`.

Commit `src/booksmart/ai/mech_inputs.py` with this message, exactly:

```
fix(calendar): let the settle override a lower gamma reason

The read withdrew a published ratio once the front settled but kept
any reason the poll gave, so a settled front could still read
gamma_median_not_positive, front_volume_zero or chain_volume_zero.
Those three rank below the settle; the stale and baseline reasons
still win.
```

## Step 3: a stale front carries no settle time (commit a test only)

In `tests/ai/test_mech_inputs.py`, find:

```python
    assert got == expected, f"GC polled 23:30Z, read {brief_at.isoformat()}: {facts.largest}"
```

Replace with:

```python
    assert got == expected, f"GC polled 23:30Z, read {brief_at.isoformat()}: {facts.largest}"
    assert (facts.front_settles_utc is None) is stale, (
        f"GC polled 23:30Z, read {brief_at.isoformat()}: settles {facts.front_settles_utc}"
    )
```

**Expected:** `44 passed`.

Commit `tests/ai/test_mech_inputs.py` with this message, exactly:

```
test(calendar): pin that a stale front drops its settle time

Nothing asserted that a front read after its ledger went stale also
loses its settle stamp, so a read that kept it passed the suite.
```

## Step 4: a stampless front has not settled before the EST cash close (commit a test only)

In `tests/ai/test_mech_inputs.py`, find:

```python
            id="product_without_a_cash_session",
        ),
    ],
```

Replace with:

```python
            id="product_without_a_cash_session",
        ),
        pytest.param(
            (_quote(_at(2026, 11, 12, 0), "NDXP", open_interest=0, volume=900),),
            _at(2026, 11, 12, 19, 30),
            _at(2026, 11, 12, 20, 30),
            NQ,
            (2.5, None),
            id="standard_time_before_the_cash_close",
        ),
    ],
```

**Expected:** `45 passed`, and ruff on both files prints `All checks passed!`.

Commit `tests/ai/test_mech_inputs.py` with this message, exactly:

```
test(calendar): pin the stampless settle before the EST close

Every cash close case sat in daylight time, so a close computed at a
fixed daylight offset passed. 20:30Z on 12 November is 15:30 EST,
half an hour before NQ's cash close, so the front has not settled.
```

## Close

Run `git log --oneline fdbf900a..HEAD` (four commits, in the order above) and `git status --porcelain`
(it must list nothing except this brief file, which you must not stage). Then print one final line:
`LEG DONE` followed by the four short shas and the last pytest summary.

## Anti-goals

- No edit beyond the four steps: no refactor, no reformatting, no other test, no new helper, no extra comment.
- Do not touch `docs/`, `tasks/`, `config/`, `skills/`, `alembic/` or any other file.
- Do not squash, reorder, amend or push commits.
- Do not run any command that can take 30 seconds or more.
