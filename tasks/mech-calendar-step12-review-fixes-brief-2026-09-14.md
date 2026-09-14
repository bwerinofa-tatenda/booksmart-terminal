# Brief: the step 12 review's findings F1 and F4, and batch 2's survivors (GLM leg, 2026-09-14)

You are the implementer. Every decision is already taken; do not re-derive or widen anything.
Source: `tasks/mech-calendar-step12-review-2026-09-14.md` (F1 major, measured fix; F4 a measured test
gap) and its mutant batch 2, whose four mutants M24 to M27 survived because no test pins the bound
values or the reference time of a rejected or unparseable envelope. F2 and F3 are NOT in scope. No
second review will run, so do exactly what is written.

- **Worktree:** `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad\wt-step12`
- **Branch:** `mech-calendar-step12`, base `8c64c980`. Work only in this worktree.
- **Files you may change:** `src/booksmart/core/booksmart_data_models.py` and
  `tests/ai/test_mech_directive_wiring.py`. Nothing else.

## Rules

1. Use PowerShell. Before any pytest, run `$env:PYTHONPATH="src"` in the same command.
2. **Every command must finish in under 30 seconds.** The only test command you may run is
   `$env:PYTHONPATH="src"; python -m pytest tests/ai/test_mech_directive_wiring.py tests/ai/test_narrative_envelope.py tests/test_migration_0047_schema.py tests/ai/test_narrative_branch.py -q -p no:cacheprovider`
   (about 15 s; call it THE SCOPED RUN). Lint:
   `python -m ruff check --no-cache src/booksmart/core/booksmart_data_models.py tests/ai/test_mech_directive_wiring.py`.
   Do not run the full suite, alembic, docker, npm, a deploy, or anything outside this worktree.
3. Commit each step on its own: `git add <exact path>` then `git commit -F <message file>`. Write each
   message file under `$env:TEMP`, never inside the worktree. Never `git add -A` or `git add .`, never
   `--amend`, never `--no-verify`, never push. The hooks run ruff, a comment budget, a test hygiene
   check and a commit message check; if one refuses, fix the cause and commit again.
4. Make each edit as an exact find and replace. Each find text below occurs exactly once; if it does
   not, STOP and report.
5. If an expected result below does not happen, STOP and report what you saw. Do not change a test
   to make it pass.

## Step 1, red: a flag-off row must hold SQL NULL (commit a test only)

In `tests/ai/test_mech_directive_wiring.py`, make three edits.

Find:

```python
from sqlalchemy import select
```

Replace with:

```python
from sqlalchemy import func, select
```

Find:

```python
async def _fusion_rows(bd):
```

Replace with:

```python
async def _sql_null_envelope_count(bd) -> int:
    async with bd.get_bd_session() as db:
        return (
            await db.execute(
                select(func.count())
                .select_from(StagingMechDirectiveModel)
                .where(StagingMechDirectiveModel.narrative_envelope.is_(None))
            )
        ).scalar_one()


async def _fusion_rows(bd):
```

Find:

```python
    assert (provider.prompts, row.narrative_envelope) == ([], None)
```

Replace with:

```python
    assert (provider.prompts, row.narrative_envelope) == ([], None)
    sql_nulls = await _sql_null_envelope_count(_init_bd)
    assert sql_nulls == 1, f"narrative_envelope IS NULL matched {sql_nulls} of 1 flag-off row"
```

**Expected:** THE SCOPED RUN prints `1 failed, 76 passed`. The one failure is
`test_a_cycle_with_the_narrative_off_leaves_the_envelope_null`, at the new assert, reading
`matched 0 of 1`. If anything else fails, STOP.

Commit `tests/ai/test_mech_directive_wiring.py` with this message, exactly:

```
test(calendar): pin SQL NULL in a flag-off envelope row

The flag-off test read the envelope back through the ORM, which maps
JSON null and SQL NULL both to None, so it could not see that the
column stores the JSON text null. It now counts IS NULL rows in SQL.
```

## Step 2, green: bind None as SQL NULL (commit the source only)

In `src/booksmart/core/booksmart_data_models.py`, find:

```python
    narrative_envelope = Column(JSONB, nullable=True)
```

Replace with:

```python
    narrative_envelope = Column(JSONB(none_as_null=True), nullable=True)
```

**Expected:** THE SCOPED RUN prints `77 passed`, and ruff on both files prints `All checks passed!`.

Commit `src/booksmart/core/booksmart_data_models.py` with this message, exactly:

```
fix(calendar): store SQL NULL when no narrative ran

JSONB defaults to none_as_null=False, so an explicit None was bound
as the JSON text null and IS NULL missed every flag-off row. The DDL
is unchanged, so migration 0047 stays as it is.
```

## Step 3: pin each envelope's bound values and cycle clock (commit a test only)

In `tests/ai/test_mech_directive_wiring.py`, make eight edits.

(a) Find:

```python
import re
from datetime import datetime, timezone
```

Replace with:

```python
import json
import re
from datetime import datetime, timezone
```

(b) Find:

```python
from booksmart.core.event_bus import EventBus
```

Replace with:

```python
from booksmart.core.event_bus import EventBus
from booksmart.core.market_hours import ET_TZ
```

(c) The module now imports `json`, so remove the local import in `_Narrator.generate`. Find:

```python
        import json

        del system_prompt, kwargs
```

Replace with:

```python
        del system_prompt, kwargs
```

(d) Find:

```python
def _pick(envelope: dict | None, *keys: str) -> tuple | None:
    return None if envelope is None else tuple(envelope[key] for key in keys)
```

Replace with:

```python
def _pick(envelope: dict | None, *keys: str) -> tuple | None:
    return None if envelope is None else tuple(envelope[key] for key in keys)


def _reference_and_cycle_clock(row) -> tuple[str | None, str]:
    stamp = row.narrative_envelope["reference_at"]
    cycle = json.loads(row.inputs_json)["calendar_facts"]["as_of_et"]
    if stamp is None:
        return None, cycle
    return datetime.fromisoformat(stamp).astimezone(ET_TZ).time().isoformat(), cycle
```

(e) In `test_envelope_round_trips`, find:

```python
    assert row.narrative_envelope["bound_values"]["price"] == "2350"
```

Replace with:

```python
    assert row.narrative_envelope["bound_values"]["price"] == "2350"
    reference, cycle = _reference_and_cycle_clock(row)
    assert reference == cycle, f"accepted envelope reference_at {reference} ET, cycle {cycle} ET"
```

(f) In `test_rejection_is_recorded_with_its_reason`, find:

```python
        "unknown_placeholder:not_a_value",
    )
```

Replace with:

```python
        "unknown_placeholder:not_a_value",
    )
    envelope = row.narrative_envelope
    got = (envelope["bound_values"].get("price"), envelope["reference_price"])
    assert got == ("2350", 2350.0), f"rejected envelope bound price, reference price: {got}"
    reference, cycle = _reference_and_cycle_clock(row)
    assert reference == cycle, f"rejected envelope reference_at {reference} ET, cycle {cycle} ET"
```

(g) In `test_an_unparseable_reply_is_recorded_as_rejected`, find:

```python
        "unparseable_reply",
        None,
    )
```

Replace with:

```python
        "unparseable_reply",
        None,
    )
    envelope = row.narrative_envelope
    got = (envelope["bound_values"].get("price"), envelope["reference_price"])
    assert got == ("2350", 2350.0), f"unparseable envelope bound price, reference price: {got}"
    reference, cycle = _reference_and_cycle_clock(row)
    assert reference == cycle, f"unparseable envelope reference_at {reference} ET, cycle {cycle} ET"
```

(h) In `test_the_shadow_cycle_row_carries_the_envelope`, find:

```python
    assert _pick(rows[0].narrative_envelope, "status", "reference_price") == ("accepted", 2350.0)
```

Replace with:

```python
    assert _pick(rows[0].narrative_envelope, "status", "reference_price") == ("accepted", 2350.0)
    reference, cycle = _reference_and_cycle_clock(rows[0])
    assert reference == cycle, f"shadow envelope reference_at {reference} ET, cycle {cycle} ET"
```

**Expected:** THE SCOPED RUN prints `77 passed`, and ruff on both files prints `All checks passed!`.

Commit `tests/ai/test_mech_directive_wiring.py` with this message, exactly:

```
test(calendar): pin each envelope's values and cycle clock

No test tied reference_at to the cycle clock, so a datetime.now
inside the narrative branch passed, and nothing pinned the bound
values or the reference of a rejected or unparseable envelope. Each
of those envelopes, and the accepted and shadow ones, now asserts
its bound price, its reference price and that reference_at is the
row's own cycle clock.
```

## Close

Run `git log --oneline 8c64c980..HEAD` (three commits, in the order above) and `git status --porcelain`
(it must list nothing except this brief file, which you must not stage). Then print one final line:
`LEG DONE` followed by the three short shas and the last pytest summary.

## Anti-goals

- No edit beyond the three steps: no refactor, no reformatting, no other test, no extra comment.
- Do not touch F2 or F3, `orchestrator.py`, `narrative.py`, `repository.py`, migration 0047, `docs/`,
  `tasks/`, `config/`, `skills/` or any other file.
- Do not squash, reorder, amend or push commits.
- Do not run any command that can take 30 seconds or more.
