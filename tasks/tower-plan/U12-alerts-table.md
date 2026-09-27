# U12: P6, the monitoring alert table (two commits and a mutation pass)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U12-alerts-table.md`.

**What and why.** A monitoring alert that fires today exists only as a Telegram message and a log
line, and docker rotates the log, so Tower's MONITOR page has nothing to read an alert back from.
This unit adds the table the alerts will be written to: migration `0048` creates
`monitoring_alerts`, and `MonitoringAlertModel` maps it. Nothing writes the table in this unit; a
later unit does. A migration runs against the live database at the next deploy, so the unit ends
with a mutation pass. It makes two commits, then the pass:

1. **R (red):** a new test file pins the seven columns the migration ships, the model against the
   migration, the migration's link to `0047`, and its downgrade. The 0005 coverage test learns that
   `0048` owns the table, and a new test holds the migration chain to one head. Four tests fail.
2. **G (green):** the migration file and the model.
3. **M (mutation, no commit):** six single changes to G's code. Each is applied, the tests run and
   must fail, and the change is reverted, leaving the tree clean.

Every change is given below as exact text. Change no other line of these files, and change no other
file: `tests/test_monitoring_alerts_table.py` (new), `tests/test_core_postgres_migration.py`,
`alembic/versions/0048_monitoring_alerts.py` (new), `src/booksmart/core/models.py`.

---

## Step R (red): the tests expect the table

#### R.1 CREATE `tests/test_monitoring_alerts_table.py`

```file
"""The monitoring alert table: what migration 0048 ships and what the model maps.

The table holds one row per monitoring alert that fired, for Tower's MONITOR
page. A model column the DDL lacks, or a type the two spell differently, passes
startup and fails at the first alert written in production.
"""

from __future__ import annotations

from episodes.ddl_reader import chain_link, model_columns, reverses, shipped_columns

from booksmart.core import models

_TABLE = "monitoring_alerts"
_MIGRATION = "0048_monitoring_alerts.py"


def test_the_migration_ships_the_seven_alert_columns():
    assert shipped_columns(_TABLE) == {
        "id": ("BIGINT", True),
        "at": ("TIMESTAMP WITH TIME ZONE", True),
        "instrument": ("TEXT", True),
        "severity": ("TEXT", True),
        "rule": ("TEXT", True),
        "value": ("DOUBLE PRECISION", False),
        "message": ("TEXT", True),
    }


def test_the_model_maps_exactly_the_columns_the_migration_ships():
    assert model_columns(models.MonitoringAlertModel) == shipped_columns(_TABLE)


def test_the_migration_revises_0047():
    assert chain_link(_MIGRATION) == ("0048", "0047")


def test_the_downgrade_drops_the_table():
    """The index goes with its table, so the table is the one name to drop."""
    assert reverses(_MIGRATION) == {_TABLE}
```

#### R.2 EDIT `tests/test_core_postgres_migration.py`

```find
import importlib.util
from pathlib import Path

from booksmart.core import models  # noqa: F401
```

```replace
import importlib.util
from pathlib import Path

from alembic.script import ScriptDirectory

from booksmart.core import models  # noqa: F401
```

#### R.3 EDIT `tests/test_core_postgres_migration.py`

```find
    # The emission-gate log (EI-5b) is owned by migration 0043.
    "ledger_gate_decisions",
}
```

```replace
    # The emission-gate log (EI-5b) is owned by migration 0043.
    "ledger_gate_decisions",
    # The monitoring alert log (TD9 item 3) is owned by migration 0048.
    "monitoring_alerts",
}
```

#### R.4 EDIT `tests/test_core_postgres_migration.py`

```find
    # The surviving signal model lives on the booksmart_data schema.
    assert booksmart_data_models.BdSignalModel.__table__.schema == "booksmart_data"
```

```replace
    # The surviving signal model lives on the booksmart_data schema.
    assert booksmart_data_models.BdSignalModel.__table__.schema == "booksmart_data"


def test_the_migration_chain_ends_in_one_head():
    """`alembic upgrade head`, which the deploy runs, refuses a chain with two heads.

    A second migration on the same parent forks the chain, and two files that
    declare the same number are reported as two heads too.
    """
    heads = ScriptDirectory(str(PROJECT_ROOT / "alembic")).get_heads()
    assert len(heads) == 1, f"the migration chain has {len(heads)} heads: {heads}"
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md R`
   - Expect four `OP` lines, `OP R.1 CREATE tests/test_monitoring_alerts_table.py`, then `OP R.2
     EDIT`, `OP R.3 EDIT` and `OP R.4 EDIT`, each naming `tests/test_core_postgres_migration.py`;
     then `APPLY R ok ops=4 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=line`
   - Expect `4 failed, 5 passed`, then `CHECK pytest exit=1`. The four `FAILED` lines, and no others:
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_migration_ships_the_seven_alert_columns`
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_model_maps_exactly_the_columns_the_migration_ships`
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_migration_revises_0047`
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_downgrade_drops_the_table`
   - The reasons, in the `E` lines: the first says `AssertionError: no migration creates
     monitoring_alerts`; the second `AttributeError: module 'booksmart.core.models' has no attribute
     'MonitoringAlertModel'`; the last two `FileNotFoundError: [Errno 2] No such file or directory:`
     and a path ending `0048_monitoring_alerts.py`. Neither the migration nor the model exists yet.
     The five that pass are the four tests this file had before and the new chain-head test: the
     chain has one head, `0047`, until G adds `0048` on top of it.
3. `node tasks/tower-plan/check.mjs ruff tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U12-alerts-table.md R`
   - Expect `STAGED M	tests/test_core_postgres_migration.py` and `STAGED A
     tests/test_monitoring_alerts_table.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] test(monitoring): ...` summary with `2 files changed, 54 insertions(+)` and
     `create mode 100644 tests/test_monitoring_alerts_table.py`; then `COMMIT R ok sha=<sha>
     files=2`.

#### R COMMIT

```message
test(monitoring): pin the monitoring alert table

TD9 item 3 gives each monitoring alert that fires a stored row, for
Tower's MONITOR page. New tests pin what migration 0048 ships: seven
columns with their types and nullability, a model that maps exactly
those, the link to 0047, and a downgrade that drops the table. The
0005 coverage test learns that 0048 owns the table, and a new test
holds the chain to one head, because the deploy's upgrade to head
refuses two. Red: neither the migration nor the model exists yet.

Step R of U12 in tasks/tower-plan.md.
```

---

## Step G (green): the migration and the model

#### G.1 CREATE `alembic/versions/0048_monitoring_alerts.py`

```file
"""Create monitoring_alerts, one row per monitoring alert that fired.

TD9 item 3. An alert existed only as a Telegram message and a log line, and
docker rotates the log, so Tower's MONITOR page had nothing to read an alert
back from. Plain table with no retention, as 0043: alerts arrive tens a day per
product. Safe to apply before the image that writes it, since older code never
names the table.

Revision ID: 0048
Revises: 0047
Create Date: 2026-09-26
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0048"
down_revision: Union[str, None] = "0047"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS monitoring_alerts (
            id BIGSERIAL PRIMARY KEY,
            at TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            severity TEXT NOT NULL,
            rule TEXT NOT NULL,
            value DOUBLE PRECISION,
            message TEXT NOT NULL
        );
        """
    )
    # MONITOR reads one product's alerts, newest first.
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_monitoring_alerts_lookup "
        "ON monitoring_alerts (instrument, at);"
    )


def downgrade() -> None:
    # The index is dropped with its table.
    op.execute("DROP TABLE IF EXISTS monitoring_alerts;")
```

#### G.2 EDIT `src/booksmart/core/models.py`

```find
    value = Column(Numeric(20, 4), nullable=False)
    labels = Column(JSONB, default=dict)


class SVIMetricModel(Base):
```

```replace
    value = Column(Numeric(20, 4), nullable=False)
    labels = Column(JSONB, default=dict)


class MonitoringAlertModel(Base):
    """One row per monitoring alert that fired (TD9 item 3, migration 0048)."""

    __tablename__ = "monitoring_alerts"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    at = Column(DateTime(timezone=True), nullable=False)
    # The product root, as `system_metrics` carries it, so one product's alerts span a roll.
    instrument = Column(Text, nullable=False)
    severity = Column(Text, nullable=False)
    rule = Column(Text, nullable=False)
    # Double precision, not numeric(p, s): a fixed scale overflowed at 10^10 (0024).
    # NULL where the alert has no reading.
    value = Column(DOUBLE_PRECISION)
    message = Column(Text, nullable=False)


class SVIMetricModel(Base):
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md G`
   - Expect `OP G.1 CREATE alembic/versions/0048_monitoring_alerts.py` and `OP G.2 EDIT
     src/booksmart/core/models.py`, then `APPLY G ok ops=2 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=line`
   - Expect `9 passed`, then `CHECK pytest exit=0`.
3. `node tasks/tower-plan/check.mjs ruff alembic/versions/0048_monitoring_alerts.py src/booksmart/core/models.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U12-alerts-table.md G`
   - Expect `STAGED A	alembic/versions/0048_monitoring_alerts.py` and `STAGED M
     src/booksmart/core/models.py`; the commit hook's `All checks passed!`; git's own `[<branch>
     <sha>] feat(monitoring): ...` summary with `2 files changed, 64 insertions(+)` and `create mode
     100644 alembic/versions/0048_monitoring_alerts.py`; then `COMMIT G ok sha=<sha> files=2`.

#### G COMMIT

```message
feat(monitoring): add the monitoring alert table

Migration 0048 creates monitoring_alerts, one row per monitoring
alert that fired: the stamp, the product root, the severity, the
rule, the reading where the alert has one, and the message. An index
on (instrument, at) serves one product's alerts, newest first. It is
a plain table with no retention, since alerts arrive tens a day per
product, and the downgrade drops it. MonitoringAlertModel maps the
same seven columns. Nothing writes the table yet.

Step G of U12 in tasks/tower-plan.md.
```

---

## Step M (mutation): every guard G added must be caught

Six mutants, each one small wrong version of G's code. Each runs as four commands: apply the
mutant, run the tests (they **must fail**, with exactly the `FAILED` lines named), apply the
revert, and check the tree is clean. Nothing in step M is committed.

- If a mutant's test command ends `CHECK pytest exit=0`, the mutant **survived**. STOP there: don't
  apply its revert, leave the tree as it is, and report the mutant id and the whole output.
- The `FAILED` lines must be exactly the ones named, no more and no fewer. Any difference is a STOP,
  as U00 says; don't apply the revert in that case either.
- `CHECK clean exit=0 lines=0` after each revert means the files are back to commit G, byte for
  byte. Any other `lines=` count is a STOP.

### Mutant M1: the migration lets a row have no rule

#### M1.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
            rule TEXT NOT NULL,
```

```replace
            rule TEXT,
```

#### M1R.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
            rule TEXT,
```

```replace
            rule TEXT NOT NULL,
```

### Run mutant M1

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M1`
   - Expect: `OP M1.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M1 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=no`
   - Expect `2 failed, 7 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines:
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_migration_ships_the_seven_alert_columns`
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_model_maps_exactly_the_columns_the_migration_ships`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M1R`
   - Expect: `OP M1R.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M1R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M2: the model refuses a row with no reading

#### M2.1 EDIT `src/booksmart/core/models.py`

```find
    value = Column(DOUBLE_PRECISION)
    message = Column(Text, nullable=False)
```

```replace
    value = Column(DOUBLE_PRECISION, nullable=False)
    message = Column(Text, nullable=False)
```

#### M2R.1 EDIT `src/booksmart/core/models.py`

```find
    value = Column(DOUBLE_PRECISION, nullable=False)
    message = Column(Text, nullable=False)
```

```replace
    value = Column(DOUBLE_PRECISION)
    message = Column(Text, nullable=False)
```

### Run mutant M2

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M2`
   - Expect: `OP M2.1 EDIT src/booksmart/core/models.py`, then `APPLY M2 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=no`
   - Expect `1 failed, 8 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_model_maps_exactly_the_columns_the_migration_ships`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M2R`
   - Expect: `OP M2R.1 EDIT src/booksmart/core/models.py`, then `APPLY M2R ok ops=1 files-written=1
     moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M3: the migration hangs off 0046, beside 0047

#### M3.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
down_revision: Union[str, None] = "0047"
```

```replace
down_revision: Union[str, None] = "0046"
```

#### M3R.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
down_revision: Union[str, None] = "0046"
```

```replace
down_revision: Union[str, None] = "0047"
```

### Run mutant M3

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M3`
   - Expect: `OP M3.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M3 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=no`
   - Expect `2 failed, 7 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines (the
     chain now forks at 0046, so it has two heads):
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_migration_revises_0047`
     - `FAILED tests/test_core_postgres_migration.py::test_the_migration_chain_ends_in_one_head`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M3R`
   - Expect: `OP M3R.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M3R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M4: the downgrade drops nothing

#### M4.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
    # The index is dropped with its table.
    op.execute("DROP TABLE IF EXISTS monitoring_alerts;")
```

```replace
    pass
```

#### M4R.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
def downgrade() -> None:
    pass
```

```replace
def downgrade() -> None:
    # The index is dropped with its table.
    op.execute("DROP TABLE IF EXISTS monitoring_alerts;")
```

### Run mutant M4

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M4`
   - Expect: `OP M4.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M4 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=no`
   - Expect `1 failed, 8 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_downgrade_drops_the_table`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M4R`
   - Expect: `OP M4R.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M4R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M5: the model names a table the migration doesn't create

#### M5.1 EDIT `src/booksmart/core/models.py`

```find
    __tablename__ = "monitoring_alerts"
```

```replace
    __tablename__ = "monitoring_alert"
```

#### M5R.1 EDIT `src/booksmart/core/models.py`

```find
    __tablename__ = "monitoring_alert"
```

```replace
    __tablename__ = "monitoring_alerts"
```

### Run mutant M5

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M5`
   - Expect: `OP M5.1 EDIT src/booksmart/core/models.py`, then `APPLY M5 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=no`
   - Expect `1 failed, 8 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line (a model
     table that no migration owns):
     - `FAILED tests/test_core_postgres_migration.py::test_0005_covers_all_core_model_tables_not_already_migrated`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M5R`
   - Expect: `OP M5R.1 EDIT src/booksmart/core/models.py`, then `APPLY M5R ok ops=1 files-written=1
     moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M6: the reading stored at a fixed scale

#### M6.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
            value DOUBLE PRECISION,
```

```replace
            value NUMERIC(20, 4),
```

#### M6R.1 EDIT `alembic/versions/0048_monitoring_alerts.py`

```find
            value NUMERIC(20, 4),
```

```replace
            value DOUBLE PRECISION,
```

### Run mutant M6

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M6`
   - Expect: `OP M6.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M6 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alerts_table.py tests/test_core_postgres_migration.py --tb=no`
   - Expect `2 failed, 7 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines:
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_migration_ships_the_seven_alert_columns`
     - `FAILED tests/test_monitoring_alerts_table.py::test_the_model_maps_exactly_the_columns_the_migration_ships`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U12-alerts-table.md M6R`
   - Expect: `OP M6R.1 EDIT alembic/versions/0048_monitoring_alerts.py`, then `APPLY M6R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

When M6's clean check prints `lines=0`, the unit is done; report as U00 says.

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U12's worktree, `<base>` the sha it
was cut from (U11's last commit on `tower/integration`), and `<main>` the main tree. `<R>` and `<G>`
are the unit's two commits. Times are the dry run's on scratch (`tasks/tower-plan.md`, W141). U12
is a high-risk unit: a schema migration on the live Timescale volume (unit map, RK6).

**Before dispatch:**

1. U12 chains on U11, so `tower/integration` holds U11's three commits: `git log --oneline -3
   tower/integration` prints `<G> feat(ws): publish every gate decision to the ledger topic`, `<R>
   test(ws): pin every gate decision onto the ledger topic` and `<P> refactor(episodes): add the
   gate decision bus event`, in that order.
2. **0048 is still free (RK6, PD83).** From `<main>` in PowerShell, after the protocol's step 1:
   ```powershell
   $names = @(git log --all --name-only --format='' -- alembic/versions)
   @($names | Select-String -SimpleMatch 'versions/0048').Count
   @($names | Select-String -SimpleMatch 'versions/0047').Count
   @(Get-ChildItem alembic\versions -Filter '0048_*').Count
   git -C <path> ls-tree --name-only HEAD alembic/versions/ | Select-Object -Last 1
   ```
   These print `0`; a count of at least 1 (the control, which shows the command reads the
   history; it was 3 on 2026-09-26); `0`; and `alembic/versions/0047_narrative_shadow_envelope.py`.
   A nonzero first or third count, or another last line, sends U12 back to the planner to renumber
   before dispatch; never renumber after it.
3. **The protocol's step 1 without `npm ci`, and no step 2.** U12 runs no frontend command: in a new
   worktree with no `frontend/node_modules` and no bytecode under `src/`, `tests/` or `alembic/`,
   the whole unit ran from the final brief (R's pytest 3,544 ms, the slowest command; both commits'
   hooks passed), and R's pytest alone took 3,273 ms in a second such worktree.
4. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

5. `git -C <path> log --oneline <base>..HEAD` prints two lines: `<G> feat(monitoring): add the
   monitoring alert table` and `<R> test(monitoring): pin the monitoring alert table`.
6. **R holds the tests, G the migration and the model.** `git -C <path> show --name-only --format=
   <R>` prints exactly `tests/test_core_postgres_migration.py` and
   `tests/test_monitoring_alerts_table.py`. For `<G>` it prints exactly
   `alembic/versions/0048_monitoring_alerts.py` and `src/booksmart/core/models.py`.
7. **Four paths change, none under `frontend/` and none Markdown.** These print `4`, then nothing,
   then nothing, then the four paths (the control, which shows the pathspecs read the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   git -C <path> diff --name-only <base>..HEAD -- frontend
   git -C <path> diff --name-only <base>..HEAD -- '*.md'
   git -C <path> diff --name-only <base>..HEAD -- '*.py'
   ```
   So the protocol's frontend gates are skipped (protocol step 5, as U06 did), and there is no Vale
   comparison.
8. **R was red for the stated reason.** The report's output for Run step R, command 2, shows the
   four `FAILED` lines and `4 failed, 5 passed`, with the messages the brief names. A different
   count or message goes back to the planner.
9. **Every mutant was killed and reverted.** For each of M1 to M6 the report shows `CHECK pytest
   exit=1` with exactly the `FAILED` lines the brief names, then `CHECK clean exit=0 lines=0` after
   its revert. Then `git -C <path> status --porcelain --untracked-files=no` prints nothing and `git
   -C <path> rev-parse HEAD` is `<G>`. A mutant reported as surviving, a missing mutant, or a
   different `FAILED` set stops the unit and goes back to the planner.
10. **Both commits added lines only.** `git -C <path> diff --numstat <base> <R>` prints `14 0
    tests/test_core_postgres_migration.py` and `40 0 tests/test_monitoring_alerts_table.py`, and
    `git -C <path> diff --numstat <R> <G>` prints `47 0 alembic/versions/0048_monitoring_alerts.py`
    and `17 0 src/booksmart/core/models.py`. Any deletion goes back to the planner.
11. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8443 passed, 2 skipped, 26
    deselected` (264,538 ms; U11's run was 8438, and U12 adds five: the four in the new file and the
    chain-head test), and `python -m ruff check --no-cache src scripts tests` prints `All checks
    passed!` (322 ms). The count is scratch's. On `tower/integration` it is the plan's protocol
    step 5 (PD123): no `failed` or `error`, and `passed` the last recorded run's plus 5.
12. **The migration proof.** From `<main>` in PowerShell, with Docker up:
    ```powershell
    powershell -NoProfile -File tasks\tower-plan\U12-migration-proof.ps1 -Root <path>
    ```
    It starts a `--rm` container of the pinned `timescale/timescaledb:2.26.1-pg16` with its port
    on `127.0.0.1` only, stamps an empty database at `0047`, runs `alembic upgrade head`, `alembic
    current` and `alembic downgrade 0047` from `<path>` through `alembic/env.py` (the path the
    deploy takes), checks each result against the lines below, and stops the container. It touches
    no running container. The last line is `PROOF ok ms=<n>` (11,689 and 10,223 ms on two runs),
    exit 0, after exactly these lines and a first line `start | <container id>`:
    ```text
    stamp | CREATE TABLE
    stamp | INSERT 0 1
    current | 0048 (head)
    columns | id bigint NO
    columns | at timestamp with time zone NO
    columns | instrument text NO
    columns | severity text NO
    columns | rule text NO
    columns | value double precision YES
    columns | message text NO
    indexes | CREATE INDEX ix_monitoring_alerts_lookup ON public.monitoring_alerts USING btree (instrument, at)
    indexes | CREATE UNIQUE INDEX monitoring_alerts_pkey ON public.monitoring_alerts USING btree (id)
    insert | 1
    insert | INSERT 0 1
    objects | 4
    objects | 0
    version | 0047
    ```
    The first `objects` line counts the table, its key, its sequence and the lookup index after the
    upgrade; the second counts them after the downgrade. Any other ending, `PROOF failed: ...` and
    exit 1, stops the unit. Then `@(docker ps -a --filter "name=u12-proof" -q).Count` prints `0`.
    The proof was checked against two planted defects: the index on `(at)` alone failed at
    `indexes`, and a downgrade that drops nothing failed at the second `objects` line (W141).

**At batch 2's landing:**

13. Before the landing, `@(git -C <main> ls-tree --name-only main alembic/versions/ | Select-String
    -SimpleMatch '/0048_').Count` prints `0`. A migration numbered 0048 that reached `main` after the
    dispatch stops the landing and goes back to the planner (PD83); the landing's full pytest run
    fails the chain-head test too.

**At batch 2's deploy:**

14. Before `scripts/deploy.ps1`, from `<main>` in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -At -c "select version_num from alembic_version; select count(*) from information_schema.columns where table_name = 'monitoring_alerts'; select indexname from pg_indexes where tablename = 'monitoring_alerts' order by indexname;"
    ```
    prints `0047` and `0`, and nothing more (measured 2026-09-26, 296 ms). The deploy applies 0048
    with the new image before any product restarts, and aborts with the live app untouched if it
    fails (PR204).
15. After the deploy, the same command prints `0048`, `7`, `ix_monitoring_alerts_lookup` and
    `monitoring_alerts_pkey`; and `docker compose --env-file .env.prod -p booksmart exec -T booksmart
    alembic current` prints `0048 (head)` among its lines (CONTRACT check 6).
16. Batch 2's `Dnnn` row for P6 (protocol, batch end) names U12's change: migration 0048 adds the
    `monitoring_alerts` table and `MonitoringAlertModel`, one row per monitoring alert that fires.
    U13 writes it; nothing reads it until U14.
