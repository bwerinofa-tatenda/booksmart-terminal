# Step 4 (A) adversarial phase review - migration 0046 and the snapshot column

```
STATUS: in progress
LAST UPDATED: 9 mutants applied on an isolated copy of 7c80147b (1 survived,
              8 killed); migration chain, three-projection leak path and the
              round-trip seam all verified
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
CONFIRMED: F1 (minor) - the `revision` identifier is unpinned; mutant A
       survives. See Findings.
OUTSTANDING: D541-drift generalization probe; other writers of
       OptionsSnapshotModel; anti-goal verification (index/backfill/alembic);
       test-4 redundancy; independent ruff --no-cache run.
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

(pending)
