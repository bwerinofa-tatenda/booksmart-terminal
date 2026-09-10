# Step 4 (A) adversarial phase review - migration 0046 and the snapshot column

```
STATUS: complete
LAST UPDATED: [leg 2] ALL FIVE outstanding items closed and on disk, plus the
              Round 2 refuted table and the cull. Last thing written was the
              F4 docstring finding with its K8 mutant, and the whole-suite K7
              run (7900 passed, 1 skipped) that settles F2 at repo scope.
              [leg 2, earlier] items 1, 2, 3 and 5: the AST
              insert-vs-projection drift probe, the OptionsSnapshotModel
              writer census, all three anti-goals (the alembic one MEASURED
              against the live database), and an independent ruff --no-cache
              run.
              [leg 1] 9 mutants applied on an isolated copy of 7c80147b
              (1 survived, 8 killed); migration chain, three-projection leak
              path and the round-trip seam all verified

TOOLS: Bash is DEAD on this session. D484 preflight, part 1: a Bash write of
       `probe-step4-opusphase.txt` with a value minted this turn left NO file
       (PowerShell `Test-Path` -> False). Part 2: `git rev-parse HEAD` through
       Bash returned EMPTY, which is impossible for that command. Both halves
       failed, so nothing Bash returns this session may be believed. PowerShell
       WORKS. Every gate below ran through PowerShell; anything I could not
       execute is labelled ANALYTIC at the claim.
CHECKED: spec 1872-2035; git show of both commits; all five files at 7c80147b;
       alembic chain around 0044/0045/0046; every consumer of the read
       projection in src/; normalize_options_snapshot_history (projection 3);
       ledger_payload's return type; size-marker convention in tests/options;
       revision-assertion convention across all 9 migration tests.
       [leg 2] AST parse of the insert-kwarg set vs the read-projection key set
       at 7c80147b; every OptionsSnapshotModel reference in src (15, one
       constructor); both insert_snapshot_with_strikes call sites traced back
       through _run_pipeline_blocking to the single _build_snapshot_data;
       scripts/etl_options_db.py as the one out-of-src writer; the full patch
       of both commits for index/backfill; live alembic_version and
       information_schema on the production database; deployed image date and
       the running container's model columns; ruff --no-cache over src scripts
       tests; git diff of the five in-scope files between 7c80147b and HEAD.
       [leg 2, round 2] 7 further mutants on isolated copies (K1, K2, K3, K6,
       K7, K8, plus controls); the WHOLE suite under K7 on a full-tree copy
       (7900 passed, 1 skipped, 26 deselected, 265.78s), which also serves as
       the green baseline the STOP conditions require; F2's proposed
       replacement test validated on a third copy for sensitivity (kills K7
       alone), resilience (survives a behaviour-preserving rename) and a
       control; tests/test_coverage_audit.py and
       tests/websocket/test_frontend_contract.py read as candidate catchers of
       a drifting column.
CONFIRMED: F1 (minor) - the `revision` identifier is unpinned; mutant A
       survives. See Findings. FIXED at df4e4d0c, do not re-report.
       F2 (major) - nothing structurally prevents an eighth column from
       drifting insert-but-not-projection, and the test whose NAME claims that
       gate asserts one key. Measured: K7 survives all 7900 tests.
       F3 (minor) - test 4 is strictly dominated by test 1; no mutant can kill
       it alone, which is a proof rather than a failed search.
       F4 (minor) - test_the_model_declares_the_column's docstring claims a
       two-direction guarantee its subset assertion does not give; mutant K8
       survives.
       Round 2 cull: 12 raw, 3 verified, 9 refuted.
OUTSTANDING: NOTHING from the five items. D541-drift generalization probe -
       DONE (F2). Other writers of OptionsSnapshotModel - DONE (clean: one
       constructor in src, both call sites share one snapshot_data producer).
       Anti-goal verification - DONE (all three hold; the alembic one measured
       live at version_num 0045 with no expiration_ledger column on the
       production table). Test-4 redundancy - DONE (F3, plus a validated
       replacement). Independent ruff --no-cache - DONE (All checks passed,
       exit 0). The Refuted section is filled. Two items left deliberately
       open, both scheduling rather than defect calls, in "Round 2 open
       questions".

```

## Subject

Step 4 (A) of `tasks/mech-calendar-plan-2026-09-08.md` (spec at lines
1872-2035), at pinned revision **`7c80147b`** (green) over **`b3f11bac`**
(red, test files only). `main` has moved to `ef651fcc`; all citations resolve
with `git show 7c80147b:<path>`.

Scope, five files, and `git show --stat` confirms exactly those five and
nothing else:

- `b3f11bac`: `tests/options/test_options_repository.py` (116), `tests/test_migration_0046_schema.py` (99) - 2 files, 215 insertions
- `7c80147b`: `alembic/versions/0046_options_expiration_ledger.py` (41), `src/booksmart/core/booksmart_data_models.py` (3), `src/booksmart/options/repository.py` (2) - 3 files, 46 insertions, **0 deletions**

## Instrument

`git archive 7c80147b -o rev.zip src tests alembic pyproject.toml` extracted to
a scratchpad directory (711 files), so every mutant below was applied to a copy
and the shared working tree was never written. Baseline in that copy:

```
python -m pytest tests/test_migration_0046_schema.py tests/options/test_options_repository.py -q
9 passed in 0.89s
```

Line endings were normalized to LF in memory before each replacement and each
mutant asserts its own pattern was found, so a "survivor" cannot be a harness
miss (the known line-ending trap). Every run ends with an unmutated control,
which came back `9 passed`.

## Mutation results

Nine mutants, one at a time, each reverted. Eight killed, one survived.

| # | Mutant | Result | Killed by |
|---|---|---|---|
| A | `revision: str = "0046"` -> `"0099"` | **SURVIVED** (9 passed) | nothing |
| C | `downgrade()` loses the `schema=` kwarg | killed | `test_downgrade_drops_the_column_from_the_same_schema` |
| D | model column `nullable=False` | killed | `test_the_column_is_nullable_jsonb_in_both_places` |
| E | model column deleted | killed (6 failed) | 4 repository tests + 2 migration tests |
| F | insert reads a typo'd source key | killed | `test_the_ledger_round_trips_through_the_public_read` |
| G | projection coerces NULL to `{}` | killed (2 failed) | tests 2 and 3 |
| H | `upgrade()` adds a SECOND column | killed | `test_upgrade_adds_the_column_where_the_model_resolves` (count) |
| I | migration `nullable=False` | killed | `test_the_column_is_nullable_jsonb_in_both_places` |
| J | migration column type `sa.Text()` | killed | `test_the_column_is_nullable_jsonb_in_both_places` |

These are in addition to the four the caller already ran (drop the projection
line; fold the schema into the name; drop the `schema=` kwarg on upgrade; drop
the `or None`), all four of which were killed.

## Findings

### F1 [MINOR] The `revision` identifier is asserted by nothing, and a mutant proves it

**Claim.** `alembic/versions/0046_options_expiration_ledger.py:22` declares
`revision: str = "0046"`, and no test in the repository reads it.
`tests/test_migration_0046_schema.py:98-99` pins `down_revision` alone.

**Command and its output.** Mutant A, applied to the isolated copy:

```
revision: str = "0046"  ->  revision: str = "0099"
python -m pytest tests/test_migration_0046_schema.py tests/options/test_options_repository.py -q
9 passed in 0.98s          <- unchanged, exit 0
```

**Failure scenario.** Alembic keys a migration on the `revision` variable, not
on the filename. With a wrong value the chain still applies (0045 -> 0099) and
`alembic_version` records `0099`; the failure lands on the *next* migration.
Step 6 of this same plan will write an 0047 whose `down_revision` is `"0046"`,
and `alembic upgrade head` then dies with `Can't locate revision identified by
'0046'` - inside `scripts/deploy.ps1`'s migrate stage, which is the exact
deploy-gate failure class this migration test exists to prevent (0030).

**Not a regression, and this is the cull half.** 0046 copied the shape of
`tests/test_migration_0033_schema.py`, which the spec explicitly directed at
line 1983, and that template omits `revision` too. Measured across all nine
migration tests: six pin both (`test_migration_0013.py:104-105`,
`test_migration_0020.py:38-39`, `test_migration_0022.py:37-38`,
`test_minute_bars_migration.py:25-26` and `:120-121`,
`test_refill_persistence.py:205-206`, `test_svi_persistence.py:157-158`), and
three pin `down_revision` only (`test_migration_0032_schema.py:94`,
`test_migration_0033_schema.py:119`, and this one at `:99`). So the gap is
inherited from the named template rather than introduced, which is why this is
MINOR and not MAJOR.

**Suggested fix.** One line in
`tests/test_migration_0046_schema.py:98`, matching the six-file majority:

```python
def test_it_chains_onto_the_current_head():
    module = _load_migration()
    assert module.revision == "0046"
    assert module.down_revision == "0045"
```

## Verified clean

- **Migration chain has a single head.** `git grep -n down_revision 7c80147b -- alembic/versions` filtered to `"0044"|"0045"|"0046"` returns exactly two lines: `0045` revises `0044`, `0046` revises `0045`. Nothing else revises `0045` and nothing revises `0046`, so 0046 is the sole head at this revision. No branch, no second 0046.
- **`downgrade()` is a true inverse.** `:36-41` drops the same column name from the same table and the same schema the upgrade added it to. Mutants C, H prove both halves are pinned.
- **The schema is a kwarg, not folded into the name.** `:32` and `:40`. The spec's own instruction (line 1895) is about the TEST reading `OptionsSnapshotModel.__table__.schema` rather than a literal, and `tests/test_migration_0046_schema.py:52` and `:66` do exactly that.
- **Nullability.** `:31` `nullable=True`, model `booksmart_data_models.py:445` `nullable=True`. Mutants D and I kill both directions.
- **Projection 3 cannot leak.** `normalize_options_snapshot_history` at `src/booksmart/websocket/history_api.py:468-494` takes an `OptionsSnapshotModel` **row**, not the repository dict, and names its 18 keys as literals. Adding a key to projection 2 therefore cannot reach the WebSocket history page by any path. This was the one way the anti-goal could have been violated without touching the forbidden file, and it is closed by construction.
- **Every consumer of the read projection is safe.** `grep get_recent_snapshots|get_latest_snapshot src/` returns 10 hits. `repository.get_recent_snapshots` has exactly one caller, `get_latest_snapshot` at `repository.py:205`; `repository.get_latest_snapshot(symbol)` has exactly one caller, `engine.py:1065` in `seed_oi_baseline`, which reads only `latest["fetched_at"]` and `latest["id"]`. The `engine.get_latest_snapshot()` at `engine.py:1180` that `context_engine.py:229` and `main.py:5181`/`:5619` call is a **different method** returning the in-memory `self._latest_snapshot`, so the ledger does not reach the specialist prompt or the WS payload by this change.
- **The round-trip test is a real round trip, not a tautology.** `ledger_payload` is `dataclasses.asdict(ledger)` (`options/expiration_ledger.py:110`) and the dataclass fields are typed `date` (`:49`, `:62`, `:80`). The test asserts `stored["front_expiration"] == FRONT.isoformat()`, a **string**. That assertion can only pass if the value went through `json.dumps(default=str)` and came back out of the store, so the test provably reads past the ORM identity map rather than echoing the object it wrote.
- **No change detector among the five files.** No test asserts a whole rendered dict (test 1 asserts named fields and three list comprehensions, not an equality against a literal dict). No test asserts on `_private` state; `__tablename__` and `__table__` are SQLAlchemy public API and dunder-exempt under `scripts/test_hygiene.py`. The migration test patches `module.op` - that is an arrange, and the mock call list *is* a migration module's only observable output, so asserting on it is asserting at the seam, not at the implementation.
- **Resilience.** The only structural coupling is the hardcoded migration filename at `tests/test_migration_0046_schema.py:26-31`, which is an ARRANGE and explicitly not evidence under D497. Reordering the model's columns, renaming `get_recent_snapshots`, or moving the insert kwarg all leave every assertion untouched.

## Refuted

(leg 1 left this pending and did not reach it. Leg 2's nine refutations are in
"Round 2 refuted" below.)


---

# Round 2 (second leg, fresh dispatch)

The first leg stopped on an HTTP 429 session limit with five OUTSTANDING items.
This section works those five and nothing else. Its nine mutants stand and were
not repeated. F1 is fixed at `df4e4d0c` and is not re-reported.

## Round 2 instrument

Bash preflight (D484, three parts). **Bash is DEAD on this session too**:

- Part 1 (did it run): a Bash write of `probe-round2-9f1c.txt`, a path unique to
  this leg, carrying a value minted this turn. PowerShell read-back of its
  CONTENT: **ABSENT**. Not `Test-Path` on a shared name, which is the probe
  shape that returns a false positive on a session that has already dispatched
  legs.
- Part 2 (can I read what it said): `git rev-parse HEAD` through Bash returned
  **EMPTY**, which is impossible for that command.
- Both halves failed. Everything below ran through **PowerShell**. Anything I
  could not execute is labelled ANALYTIC at the claim.

Working tree HEAD at dispatch: `a40ce009`. Every citation resolves with
`git show 7c80147b:<path>`.

## Round 2 findings

### F2 [MAJOR] Nothing structurally prevents an eighth column from drifting, and the test NAMED as that gate does not check it

**Item 1 of the outstanding list.**

**Measured, not read by eye.** An AST probe over
`git show 7c80147b:src/booksmart/options/repository.py` and
`:src/booksmart/core/booksmart_data_models.py`, extracting the
`OptionsSnapshotModel(...)` keyword set at `repository.py:100` and the
projection dict keys at `repository.py:182`:

```
INSERT kwargs   (line 100): 20
PROJECTION keys (line 182): 15
IN INSERT, NOT IN PROJECTION (6):
    gex_basis, gross_gex, oi_coverage, spot_source,
    total_gex_vol, total_gex_weighted
IN PROJECTION, NOT IN INSERT (1):
    id                        <- IDENTITY PK, correct
MODEL columns (22)
MODEL cols NOT in projection (7): created_at + the six above
MODEL cols NOT in insert (2): created_at, id      <- both auto-populated
PROJECTION keys not model columns (0): []
```

**So step 4 added no new drift.** The set is exactly D541's six, unchanged, and
`expiration_ledger` is in both halves. That half is clean, and this finding does
not relitigate those six.

**The finding is the structure.** Nothing in the five files, and nothing
anywhere in `tests/`, compares those two sets. The insert kwargs live in a
constructor call and the projection lives in a dict literal 82 lines away in the
same file; an eighth column is added to one and not the other by exactly the
edit that produced the six. Step 4 got the seventh right **by hand**.

**And it is worse than a plain gap, because a test already carries the gate's
name.** `tests/options/test_options_repository.py:104` is
`test_the_read_projection_carries_every_key_the_insert_writes_for_this_plan`,
and its whole body is `assert "expiration_ledger" in header` (`:116`). Someone
grepping for a projection-parity gate finds that name and concludes one exists.
The docstring at `:107-111` is honest about the narrowing; the name is not, and
the name is what a grep returns.

**Cheapest gate, and it belongs in this plan.** It replaces test 4 in the file
step 4 already wrote, costs about eight lines, adds no anti-goal, needs no AST,
and reads the mapped columns off the model at runtime:

```python
_KNOWN_UNPROJECTED = frozenset({  # D541: written, never read back
    "created_at", "gex_basis", "gross_gex", "oi_coverage",
    "spot_source", "total_gex_vol", "total_gex_weighted",
})

async def test_the_read_projection_covers_every_column_but_the_known_drift(bd_session):
    header = await _write_then_read(bd_session, _snapshot())
    model_cols = set(OptionsSnapshotModel.__table__.columns.keys())
    assert model_cols - set(header) == _KNOWN_UNPROJECTED
```

D541's six stay in a named, frozen allowlist, so nothing deferred becomes this
step's problem. It fails the moment a **seventh** drifts, and the only way to
make it pass again is to edit the allowlist, which is visible in review.
Verified below to pass at `7c80147b` and to kill a mutant that the four shipped
tests all survive.

## Round 2 verified clean

- **Item 2: no other writer of `OptionsSnapshotModel` exists in `src/`.**
  `git grep -n "OptionsSnapshotModel" 7c80147b -- src` returns 15 hits and
  exactly **one** is a constructor: `repository.py:100`. The rest are the class
  definition (`booksmart_data_models.py:414`), an import (`repository.py:14`), a
  docstring (`:43`), three `select()` clauses (`:173`, `:174`, `:175`), and
  seven read-side references in `websocket/history_api.py` (`:33`, `:468`,
  `:883`, `:1510`, `:1511`, `:1515`, `:1519`), all `select`, none a write.
  `git grep -n "options_snapshots" 7c80147b -- src scripts` adds `main.py:1289`
  (a retention tuple, a DELETE by age) and `history_api.py:882` (a `_DomainSpec`
  read). **No raw SQL INSERT into `options_snapshots` exists in `src/` at all**,
  and no `insert(OptionsSnapshotModel)` bulk load.
- **Item 2: both `insert_snapshot_with_strikes` call sites share one
  `snapshot_data` producer, so step 5's fix at `cc667a08` covers both.** The two
  `await` sites are `engine.py:219` and `engine.py:1335`. Neither builds
  `snapshot_data` itself: both receive it from the 7-tuple returned by
  `_run_pipeline_blocking` (`engine.py:1196`, returning at `:1252`, consumed at
  `:203` and `:1319`), and `_run_pipeline_blocking` is the sole caller of
  `_build_snapshot_data` (`engine.py:1242`;
  `git grep _build_snapshot_data 7c80147b -- src` returns exactly the `def` at
  `:313` and that one call). **There is no writer in `src/` that bypasses
  `_build_snapshot_data`**, so the interesting case the caller flagged does not
  exist here.
- **Item 2: the one writer outside `src/` is column-driven and correct to leave
  it NULL.** `scripts/etl_options_db.py:123` bulk-loads `OptionsSnapshotModel`
  via `TableSpec("options_snapshots", OptionsSnapshotModel)`. It builds each row
  with `_build_row(model, source_row, ...)` (`:413`) from
  `SELECT * FROM options_snapshots` on the **retired SQLite archive** (`:403`),
  so a column the archive does not have is absent from the dict and lands NULL.
  That is correct: those rows predate the ledger by construction. It is a
  one-shot archive migration that `TRUNCATE`s its targets first (`:385-389`),
  not a live writer, and it is out of scope (`scripts/`, not `src/`).
- **Item 3: anti-goal "no index" holds.** The whole of
  `alembic/versions/0046_options_expiration_ledger.py` at `7c80147b` is 41
  lines: `op.add_column` at `:26-30` and `op.drop_column` at `:36-40`. No
  `op.create_index`, no `op.execute`, no `sa.Index`. The model diff is +3 lines
  and leaves `__table_args__` untouched: `git show 7c80147b` renders
  `Index("idx_options_snapshots_symbol_time", ...)` as unchanged context.
- **Item 3: anti-goal "no backfill" holds.** Neither commit contains an
  `op.execute`, an `UPDATE`, or any data statement. `git show --stat` over both:
  `b3f11bac` is 2 files / 215 insertions / **0 deletions**, both under `tests/`;
  `7c80147b` is 3 files / 46 insertions / **0 deletions**. 46 insertions is 41
  (new migration) + 3 (model) + 2 (repository), which accounts for every added
  line and leaves no room for one.
- **Item 3: anti-goal "no alembic command against a target" holds, and this is
  MEASURED against the live database rather than inferred from the diff.**
  ```
  docker compose --env-file .env.prod -p booksmart exec -T timescaledb \
    psql -U booksmart -d booksmart \
    -c "select version_num from alembic_version;" \
    -c "select column_name from information_schema.columns
        where table_schema='booksmart_data' and table_name='options_snapshots'
          and column_name='expiration_ledger';"

   version_num
  -------------
   0045           <- 0046 has NEVER been applied
  (1 row)

   column_name
  -------------
  (0 rows)        <- the column does not exist on the production table
  ```
  The automated path is clean too: `tests/test_migration_0046_schema.py` loads
  the module with `importlib.util.spec_from_file_location` (`:36-40`) and
  patches `module.op` (`:45`, `:59`, `:87`), so it never constructs an alembic
  context or opens a connection.
- **The pending state is not a live hazard, checked so it would not be reported
  as one.** The deployed image is `2026-09-07T06:28:59Z`, three days older than
  `7c80147b` (`2026-09-10T05:14:58+02:00`), and the running container answers
  `False` to
  `'expiration_ledger' in OptionsSnapshotModel.__table__.columns.keys()`. So the
  live code does not declare the column the live table lacks, and the two agree.
  `scripts/deploy.ps1` migrates from the freshly built image **before** it
  recreates (`:477-559`), so the ordering on the next deploy is already safe.
- **Item 5: independent ruff, uncached.** From the repo root, against the
  working tree (`a40ce009`):
  ```
  $env:PYTHONPATH="src"; python -m ruff check --no-cache src scripts tests
  All checks passed!
  ----- EXIT CODE: 0 -----
  ```
  The output is non-empty, so this is not the false-clean shape a dead shell
  produces. Note the scope: this is HEAD, not `7c80147b`. The five files under
  review are byte-identical between the two revisions except for
  `tests/test_migration_0046_schema.py`, which gained F1's one-line fix at
  `df4e4d0c`.

## Round 2 mutation results (item 4, and F2's evidence)

Isolated copies, never the shared working tree. `git archive 7c80147b` extracted
to a scratchpad (711 files for the targeted battery, 2,269 for the whole tracked
tree). Line endings normalized to LF in memory before each replacement, each
replacement asserts its pattern was found **exactly once**, every mutant
reverted, and every run ends with an unmutated control. Baseline in the copy:
`9 passed in 1.01s`.

Five mutants, all aimed at the seam the caller observes (the dict
`get_latest_snapshot` returns), not at the line a test names.

| # | Mutant | t1 round_trips | t2 no_ledger | t3 empty_null | t4 carries_every_key | proposed |
|---|---|---|---|---|---|---|
| K1 | projection line deleted | KILL | KILL | KILL | KILL | KILL |
| K2 | projection reads `r.bucket_metrics` | KILL | - | - | - | - |
| K3 | projection coerces `or {}` | - | KILL | KILL | - | - |
| K6 | projection key renamed to `..._ledgerX` | KILL | KILL | KILL | KILL | KILL |
| K7 | **an EIGHTH column drifts** (model + insert, no projection) | - | - | - | - | **KILL** |
| -- | CONTROL, unmutated | - | - | - | - | - |

`t1..t4` are the four in `tests/options/test_options_repository.py` at
`7c80147b`. K2 is the mutant the first leg logged as F; K3 is its G. Raw counts
over the nine shipped tests: K1 `4 failed, 5 passed`, K2 `1 failed, 8 passed`,
K3 `2 failed, 7 passed`, K6 `4 failed, 5 passed`, K7 `9 passed`, control
`9 passed`.

The `proposed` column is F2's replacement test, measured on a **second** isolated
copy where it is installed, so those runs are out of ten: K1 `5 failed, 5
passed`, K6 `5 failed, 5 passed`, K7 `1 failed, 9 passed`, control `10 passed`.
Every cell in the table was executed; none is inferred.

**K7 is the finding.** An eighth column added to the model and to the insert and
not to the projection leaves all nine shipped tests green. That is F2, measured
rather than argued.

### F3 [MINOR] Test 4 is dominated by test 1, and no mutant can kill it alone

**Item 4 of the outstanding list. The answer is that test 4 pins nothing the
other three do not, and this is a proof rather than a failed search.**

The two tests have an **identical arrange**. Both call
`_write_then_read(bd_session, _snapshot(expiration_ledger=_ledger_payload()))`:
the same helper (`:63-68`), the same argument, and a deterministic payload,
since `build_expiration_ledger` is handed an explicit
`evaluation_date=EVALUATION_DAY` (`:48`) so no clock enters. `bd_session` is
function-scoped and disposes its engine, so both start from an empty store.

Test 4's whole body after that arrange is one assertion (`:116`):

```python
assert "expiration_ledger" in header
```

Test 1's very next statement after the same arrange is (`:76`):

```python
stored = header["expiration_ledger"]
```

That subscript raises `KeyError` under **exactly** the condition test 4's
assertion catches, and test 1 then asserts seven more things. So for every
mutation M: *test 4 fails under M* implies *test 1 fails under M*. Test 4 is
strictly dominated. **This is not "I looked for a mutant that kills only test 4
and did not find one". No such mutant can exist**, which is the demonstration the
caller asked for.

The measured kill sets agree: t4 = {K1, K6} is a strict subset of
t1 = {K1, K2, K6}.

**Judged on both `pin-the-defect` axes.**

- **Sensitive: no.** Marginal sensitivity is zero. Every mutant it kills is
  killed by test 1, and by tests 2 and 3 as well.
- **Resilient: yes.** It asserts through the public read seam, not on private
  state and not on a rendered dict, so it is not a change detector. Measured:
  under a behaviour-preserving rename of `get_recent_snapshots` (plus its one
  internal caller at `repository.py:205` and its `bd_degraded` label) all ten
  tests stayed green, so no assert moved.

So the axis-2 verdict is clean and the axis-1 verdict is empty. Under D497 that
is a test whose only remaining property is maintenance cost.

**The fix is to REPLACE it, not delete it**, and that is the whole connection to
F2: the name test 4 already carries
(`..._carries_every_key_the_insert_writes...`) is the name of the check that is
missing. Deleting it loses a correctly named slot; replacing its body with F2's
assertion makes the name true.

### The proposed replacement, validated on both axes

Measured on a third isolated copy (`rev3`), with the test installed and one
import added:

```
Q1  unmutated at 7c80147b, proposed test installed      -> 10 passed
Q2  K7 applied (an EIGHTH column drifts)                -> 1 failed, 9 passed
      failed: test_the_read_projection_covers_every_column_but_the_known_drift
Q3  behaviour-preserving rename of get_recent_snapshots -> 10 passed
    CONTROL (reverted, test still installed)            -> 10 passed
```

Q2 is the load-bearing line: under K7 the proposed test is the **only** one of
the ten that fails, so it kills a defect every shipped test survives. Q3 is the
resilience axis: a rename that changes no behaviour moves nothing. Q1 and the
control rule out a harness miss in either direction.

### F2 at repo scope: K7 survives the WHOLE suite, not just the nine

The targeted battery only proves the nine in-scope tests miss K7. To settle
whether anything **anywhere** catches it, K7 was applied to a fourth isolated
copy holding the entire tracked tree at `7c80147b` (`git archive 7c80147b` with
no pathspec, 2,269 files, so `config/`, `skills/` and `scripts/` are present and
collection succeeds where the source-only archive gave 49 collection errors):

```
python -m pytest tests -q -p no:cacheprovider --no-header   # PYTHONPATH=src
7900 passed, 1 skipped, 26 deselected, 242 warnings in 265.78s (0:04:25)
EXIT: 0
```

**Not one test in the repository fails when an eighth column is added to the
model and the insert and not to the read projection.** F2 is measured at repo
scope, not argued from two files.

That run doubles as the baseline check the STOP conditions require: the suite is
green at `7c80147b`, so nothing here was failing before the change.

### F4 [MINOR] The migration test's docstring claims a two-direction guarantee its assertion does not give

`tests/test_migration_0046_schema.py:71-77` at `7c80147b`:

```python
def test_the_model_declares_the_column():
    """A column in the migration and not the model is invisible to the writer.

    One in the model and not the migration fails the INSERT on a fresh database.
    Only checking both together catches either direction.
    """
    assert _COLUMNS <= set(OptionsSnapshotModel.__table__.columns.keys())
```

`_COLUMNS` is `{"expiration_ledger"}` (`:33`), the set the **migration** adds. So
the assertion checks *migration columns are a subset of model columns*, which is
direction one only. Direction two, a column in the model with no migration
behind it, is checked by nothing, and that is the direction the docstring calls
out as failing "the INSERT on a fresh database". A fresh database is not
hypothetical here: the `alembic/versions/` chain is how the live Timescale
volume is rebuilt.

**Mutant K8, applied and measured**, isolating that direction from K7's insert
half. Add `calendar_summary = Column(JSONB, nullable=True)` to the model and
change nothing else, no migration and no insert:

```
K8 (model column, no migration, no insert, no projection): 9 passed in 0.92s
```

It survives, including `test_the_model_declares_the_column` itself.

**Suggested fix is the docstring, not the test.** A per-migration test genuinely
cannot assert direction two: 0046 must not start failing because a later 0047
adds a column, so the subset is the correct assertion shape. What is wrong is
the sentence claiming otherwise. Either delete "Only checking both together
catches either direction", or say what is true: *this checks the migration's
columns reach the model; the reverse direction is not covered here.* Building
the real direction-two gate means an `alembic check` style
autogenerate-diff, which is a separate concern and outside this plan's step 4.

**Why this is worth a line at all, and it is the same shape as F2.** Two of the
nine tests in this change advertise a guarantee stronger than they deliver, and
a single mutant walks through both: K7 adds a model column with no migration
**and** no projection, and neither test 4's parity name nor this docstring's
"either direction" stops it. The code is right in both places; the prose around
it is what a future reader will trust and should not.

## Round 2 refuted

Nine raw findings this leg did not survive verification.
 They are listed because
a dropped finding reads as never investigated.

| # | Raw finding | Why it is refuted |
|---|---|---|
| R4 | `expiration_ledger=... or None` (`repository.py:116`) silently drops a legitimately empty ledger | It is deliberate and pinned. `test_an_empty_ledger_persists_as_null_not_empty` (`:98-101`) asserts `{}` becomes NULL, and the first leg's mutant on the `or None` was killed. A real payload cannot be falsy anyway: `ledger_payload` is `dataclasses.asdict(ledger)` (`expiration_ledger.py:110`), which always carries `version`. |
| R5 | The production table has no `expiration_ledger` while the model declares it, so every snapshot INSERT will fail | Measured false. The deployed image is `2026-09-07T06:28:59Z`, three days older than the commit, and the running container answers `False` to `'expiration_ledger' in OptionsSnapshotModel.__table__.columns.keys()`. Code and table agree. `scripts/deploy.ps1` migrates before it recreates (`:477-559`), so the next deploy orders them correctly. |
| R6 | Some writer bypasses `_build_snapshot_data` and leaves the column NULL after step 5 | No such writer exists. Both `insert_snapshot_with_strikes` call sites (`engine.py:219`, `:1335`) take `snapshot_data` from `_run_pipeline_blocking`'s 7-tuple, and that function is the only caller of `_build_snapshot_data` (`:1242`). |
| R7 | `scripts/etl_options_db.py` writes snapshot rows without the column | True and correct. It is a one-shot archive migration off the retired SQLite `options.db`, whose rows predate the ledger, and `_build_row` is model-driven so a missing key lands NULL. Not a live writer, and `scripts/` is outside item 2's scope. |
| R8 | JSONB on the SQLite test backend makes the round-trip test a false green | Refuted twice. The suite runs green on `sqlite+aiosqlite://` (9 passed), and the round trip is provably real: the test asserts `stored["front_expiration"] == FRONT.isoformat()`, a **string**, which only appears if the `date` went through `json.dumps(default=str)` and came back out of the store. |
| R9 | Test 4 is a change detector, coupled to structure | Refuted by measurement. Under a behaviour-preserving rename of `get_recent_snapshots` plus its one internal caller, all ten tests stayed green. Test 4's problem is zero sensitivity (F3), not brittleness. |
| R10 | `id` is in the read projection and not in the insert, so drift runs in both directions | Not drift. `id = Column(BigInteger, Identity(), primary_key=True)`, populated by the database, so it cannot appear in the insert. Same for `created_at`, which has a Python-side `default=`. Those are the only two model columns absent from the insert. |
| R11 | Step 4 violated the no-index anti-goal through `__table_args__` | Refuted. `git show 7c80147b` renders `Index("idx_options_snapshots_symbol_time", ...)` as unchanged context, and the model diff is +3 lines, all inside the column block. |
| R12 | F2's scope claim is too wide, because `tests/websocket/test_frontend_contract.py` or `tests/test_coverage_audit.py` would catch a drifting column | Refuted by the whole-suite run: K7 gives `7900 passed, 1 skipped`. `test_coverage_audit.py` asserts retention `DELETE` SQL strings, and `test_frontend_contract.py` asserts each normalizer emits the contract's **required** fields, a subset check that an added column cannot fail. |

## Round 2 cull

12 raw findings, **3 verified** (F2 major, F3 minor, F4 minor), **9 refuted**.
Leg 1's F1 is separate and is already fixed at `df4e4d0c`.

## Round 2 open questions

- **Whether the F2 gate belongs in step 4 or in a later step of this plan is a
  scheduling call, not a defect call.** The evidence says the gate is cheap
  (eight lines, one import), lands in a file step 4 already wrote, replaces a
  test that pins nothing, and adds no anti-goal. Whether it ships now or as its
  own step is the operator's.
- **Not checked: whether any of D541's six columns has a live consumer that
  wants it.** Out of scope by the caller's own instruction, and unrelated to
  step 4.
