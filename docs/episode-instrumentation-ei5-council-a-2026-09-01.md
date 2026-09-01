# EI-5 / step 6 / step 7 council review - LEG A (defects and correctness)

```
STATUS: complete
LAST UPDATED: full report written; all 24 raw findings adjudicated; 36-mutant pass complete
TOOLS: **Bash tool is DEAD on this host.** `echo probe-legA-7f3k > <scratchpad>/legA.txt` returned
empty and a PowerShell `Test-Path` on that file returned `False`, so nothing executed and no file
was created. Every command in this report ran through the `PowerShell` tool; files were read with
`Read` and searched with `Grep`. Every claim below is EXECUTED unless labelled ANALYTIC at the
claim itself.
LEG: A (defects and correctness). Leg B ran concurrently on another axis and was not consulted.
RANGE: `8daf94d9~1..adf4efaa`, all local, branch main.
CONFIRMED: V1-V15 (15 findings verified)
REFUTED: R1-R9 (9 candidate findings refuted against the code or the live system)
OUTSTANDING: none
```

---

## VERDICT: **NEEDS-FIXES**

Nothing in this range ships wrong at deploy, so there is no blocker. The migration gate holds, the
DDL agrees with the models under mutation, the new try/except on the live emission path is
load-bearing, and the gate write cannot reach `_arm`. Four majors, all fixable without touching
the shape of the work.

The one finding I would not ship without is **V2**, because it is the same defect step 7 exists to
close, on the same table, in live product code, and the range did not find it.

**Cull: 24 raw findings -> 15 verified, 9 refuted.** Mutation: 36 mutants applied, 27 killed,
9 survived (2 of them equivalent). Suites run: 289 passed.

---

## MAJOR

### V1. `scripts/replay_signal_construction.py:660-667` - the unscoped lookup three statements above the one that was fixed

`adf4efaa` fixed `LIFECYCLE_EVENTS_SQL` (`:82-91`) by adding
`AND split_part(instrument, ':', 1) = split_part(:instr, ':', 1)`. The `signal_attempts` lookup
immediately above it was left unscoped:

```sql
SELECT decision_json FROM booksmart_data.signal_attempts
WHERE signal_id = :sid AND decision_json IS NOT NULL
ORDER BY created_at DESC LIMIT 1
```

`signal_id` here is the `signal_code`, which by design carries no product component, and
`count_signals_for_session` makes the sequence per-product on purpose. So this joins across
products.

**Measured, live DB:** 39 signal codes collide across products, several across all three, and
**43 of 158 replayed signals (27%) take their `decision_json` from another product.** Compare the
range's own measured figure for the sibling script it did fix: 6 of 310 (2%). The larger of the two
was left in place.

The failure is silent and it is the worst shape for a study: `ORDER BY created_at DESC LIMIT 1`
always returns a row, so the replay reports a decision, it is just another product's decision. P8
and DE-7 fit thresholds against this output.

**Fix:** lift the statement to a module constant beside `LIFECYCLE_EVENTS_SQL`, add
`AND split_part(instrument, ':', 1) = split_part(:instr, ':', 1)`, bind `row.instrument`, and give
it the same arm `LIFECYCLE_EVENTS_SQL` got. The argument for it is the one `adf4efaa`'s own commit
message already makes.

### V2. `src/booksmart/websocket/history_api.py:910-916` - `signal_events` is the one bd-store domain with no product scope

```python
    "signal_events": _DomainSpec(
        SignalEventModel,
        "ts",
        "bd",
        normalize_signal_event_history,
        keying="optional",
    ),
```

`product_stamped` defaults to `False` (`:816`). With `keying="optional"` and
`product_stamped=False`, `_resolve_key` (`:1324-1330`) returns `None` when the request carries no
explicit instrument, and `:1408` is `if key is not None and spec.key_attr is not None:` - so **no
instrument filter is applied at all.**

Every sibling domain on the shared `booksmart_data` schema sets `product_stamped=True`:
`specialist_findings` (`:940`), `fusion_panels` (`:948`), `staging_market_briefs` (`:956`),
`mech_directives` (`:966`), `signal_attempts` (`:977`), `regime_transitions` (`:988`),
`pattern_episodes` (`:999`). Each of those has a test asserting the flag by name
(`tests/websocket/test_history_signal_attempts.py:125`,
`tests/websocket/test_history_pattern_episodes.py:124`,
`tests/websocket/test_history_regime_transitions.py:105`,
`tests/websocket/test_history_specialists.py:132` and `:435`), several with a comment naming this
exact hazard: *"no-explicit requests scope to the process root (prefix), not bleed."*
`signal_events` has neither the flag nor a test.

**Measured, live DB:** `booksmart_data.signal_events` holds 304 rows - GCZ6 95, ESU6 91, NQU6 88,
GCQ6 30 - and 230 rows across all three products in the last 30 days. So a GC dashboard requesting
this domain today gets roughly 59% foreign rows. `signal_events` is a live requested domain:
`frontend/src/types/history.ts:42`.

It is broken in the other direction too. With `product_stamped=False` an explicit instrument
returns `str(explicit)` with no `%`, which `:1412-1413` turns into `key_col == key`, an exact
match. `signal_events.instrument` is stored fully qualified, so a client passing a root (`GC`) or a
bare contract (`GCZ6`) gets zero rows rather than a scoped set.

This is priority 3 of the dispatch, and the answer to it is no: `summarize_signal_events` was not
the last unscoped reader of this table.

**Fix:** add `product_stamped=True` to the spec, plus the assertion its seven siblings all carry.
One keyword and one arm. Note that the two frontend comments for the sibling domains explicitly
annotate them as product-stamped (`history.ts:51`, `:55`) while `:42` does not, so the omission is
visible on that side too.

### V3. `src/booksmart/core/models.py`, `gate_decision_to_row_dict` - the `conviction`/`raw_conviction` swap is unpinned

Mutant M33 swapped the two fields in the row dict and the full episode + gate suite stayed green.

`tests/episodes/test_gate_decision_persistence.py` builds every decision through one helper:

```python
def _decision(*, emit=True, enabled=True, conviction: float = 0.42,
              raw_conviction: float = 0.42, threshold: float = 0.36, ...)
```

The pair agrees in every arm, so no assertion can tell them apart. Since
`conviction = min(1.0, max(0.0, raw))` (`src/booksmart/episodes/ledger.py:422`), the two differ
**only** when `raw` leaves `[0, 1]` - which is precisely the saturation regime `raw_conviction`
exists to record. The column's own stated purpose is *"the sum before the clamp, so the size of the
saturation dead zone stays measurable from the record rather than only arguable from the code."* A
swap makes that column report the clamped value and the dead zone unmeasurable, and nothing fails.

This is a third instance of the defect class `c5b21979`'s own commit message says it found and
fixed twice in this range: *"a value read from the wrong neighbour on the same config object, so
they are invisible while the shipped pair happens to agree."* The shipped code is correct; the
guard is not.

**Fix:** give `_decision()` distinct defaults (for example `conviction=0.42, raw_conviction=1.30`),
and add one arm on a saturated decision asserting both columns independently. That kills M33 and
also pins the clamp itself, which nothing currently does at the persistence layer.

### V4. `src/booksmart/episodes/detectors/break_accept.py:149-152` - `observed` is sampled only where the candidate is promoted

```python
        candidate.observed = {
            "acceptance_closes": consecutive_closes,
            "acceptance_volume": volume_outside,
        }
```

This runs on the acceptance branch only, so `observed` records the closes and volume of episodes
that **passed** the bar. The rejections carry no row. The same holds for
`stop_run_reclaim.py:191-194`, whose candidate is opened only when
`abs(displacement_ticks) >= self.min_penetration_ticks` (`:161`).

EI-5a's stated purpose is to make the DE-7 thresholds fittable from the record. A sample truncated
at the current bar can only ever argue for **raising** it: there is no evidence in the table about
what happens below the threshold, so the fit is censored on one side and the estimate is biased in
a known direction. That is a design-level error a green suite cannot see, and it will not be
visible until someone tries the fit and finds the distribution has a wall at the threshold.

STOP_RUN_RECLAIM has a partial escape - `sweep_events.displacement_ticks` is persisted
independently, so the sub-threshold tail is recoverable from another table. BREAK_ACCEPT has none:
`ValueAreaExcursionEvent` carries the rejection's `closes` and `volume_outside` and is persisted
nowhere.

**Fix (smallest that restores the sample):** set `candidate.observed` at the point the excursion is
first measured rather than at acceptance, so a candidate that never accepts still carries what it
was measured at when it resolves. If the two-sided sample is deliberately out of scope for EI-5a,
say so in the commit and in `docs/market-dynamics-ledger.md`, because whoever runs the fit will
otherwise read the wall as a property of the market.

---

## MINOR

### V5. `scripts/replay_signal_construction.py:720-731` - the shadow sweep is unscoped, and its de-dup is cross-product

```python
        attempt_rows = conn.execute(text(
            "SELECT signal_id, signal_type, decision_json FROM booksmart_data.signal_attempts "
            "WHERE created_at >= :since AND decision_json IS NOT NULL "
            "AND outcome <> 'EMITTED' ORDER BY created_at"), {"since": since_dt}).fetchall()
        for arow in attempt_rows:
            if arow.signal_id and arow.signal_id in emitted_codes:
                continue
```

Two problems on one loop: the query has no product predicate, and `emitted_codes` is a desk-wide
set, so a GC attempt is skipped because ES emitted a signal under the same code.

**Measured: 0 rows match today** (`decision_json IS NOT NULL AND outcome <> 'EMITTED' AND signal_id
IS NOT NULL`), so this is latent rather than active. It is on the same page as V1 and should be
fixed in the same edit.

### V6. Copy semantics on `observed` are unpinned (M12, M14)

`src/booksmart/episodes/base.py` copies rather than aliases in two places, and its own comment
gives the reason (*"an optional argument defaulting to a literal dict would share one across every
candidate the process ever opens"*). Both mutants survived:

- M12 - `dict(observed or {})` -> `observed if observed is not None else {}` at open.
- M14 - `observed=dict(candidate.observed)` -> `observed=candidate.observed` at `_close`.

The comment states a property the tests do not hold. Aliasing at `_close` is the one that would
actually bite: the event and the candidate would share a dict, and a detector that measures again
after resolve would retroactively rewrite the row already queued for the batch writer.

**Fix:** one arm that mutates the source dict after the candidate is opened, and one that mutates
`candidate.observed` after `_close`, asserting neither reaches the event.

### V7. The bare-label design intent is unpinned (M26)

Step 6 deliberately qualifies the instrument **only** at the `to_signal()` boundary and leaves
`EpisodeEmission.instrument` and every `episodes.*` log line bare. Mutant M26, which qualifies the
emission label itself, survived. A later change that "tidies up" the label passes the suite while
moving every log line's instrument, which is the field a diagnosis joins on.

### V8. Migration `0042`'s `downgrade()` is unpinned (M32)

`tests/episodes/ddl_reader.py` parses `upgrade()` DDL text only, and never reads `downgrade()`.
Replacing 0042's downgrade body with `pass` survives. Low impact - a downgrade here is a manual
operation - but the file reads as gated and is not.

### V9. Gate-write ordering is unpinned (M34)

Moving `self._store_gate_decision(decision)` to after `self._arm(...)` in
`src/booksmart/episodes/runner.py:773-774` survives. The current order is correct and deliberate:
`_arm` is the irreversible half, so the diagnostic queue append belongs in front of it. Nothing
holds that.

### V10. `test_the_row_dict_writes_only_columns_the_model_has` checks one direction

It asserts `set(_row()) - columns == {}`, so a column the model has and the row dict never fills is
invisible. `id` and `created_at` are the two legitimate absences, so the reverse assertion needs an
explicit allowlist - which is exactly what makes it worth writing, because the allowlist is then
the place a third absence has to be justified.

### V11. `split_part(instrument, ':', 1)` compares CONTRACT, not ROOT

The predicate `adf4efaa` added compares `GCZ6` to `GCZ6`, where `product_scope` would compare
`GC%`. Across a contract roll the two disagree: a signal created as `GCQ6` whose lifecycle event is
stamped `GCZ6` after the roll will not join. **`signal_events` holds 30 `GCQ6` rows against 95
`GCZ6` today**, so a roll boundary is in the data. Narrow and rare, but the scripts are now
strictly stricter than the library predicate they are modelled on, and the divergence is not
recorded anywhere.

### V12. `summarize_signal_events` `total` silently excludes NULL `update_type`

`total = sum(update_type_counts.values())` and the dict comprehension skips a NULL key, so `total`
is not the row count of the window. Pre-existing, but the function was rewritten in this range and
the number is read as a total.

### V13. Step 6 fixes forward and leaves the existing bare rows behind

**Measured:** `booksmart_data.signals` holds 11 bare-instrument rows from the pre-step-6 episode
emissions (ESU6 x3, GCZ6 x3, NQU6 x5). Step 6 makes new rows qualified and backfills none, so the
EI-4 consumer this change exists for still misses those 11. Nothing breaks today, because the
readers on that path all use `product_scope`'s root prefix, which matches both forms. Worth one
line in the commit or a one-statement backfill; `scripts/backfill_signal_codes.py` is the
precedent.

### V14. A missing `ledger_gate_decisions` costs 0.75s of every flush cycle and raises a CRITICAL

ANALYTIC in its trigger, EXECUTED in its mechanism. `flush_once`
(`src/booksmart/recorder/batch_writer.py:285-307`) iterates tables sequentially and awaits each, and
`_write_with_retry` (`:326-346`) burns `_FLUSH_MAX_RETRIES = 3` with delays `(0.05, 0.2, 0.5)`
before raising. So a table that does not exist adds four failed round trips plus 0.75s of sleep to
**every** flush cycle, charged to every other table in the same cycle (the code says so itself at
`:304-307`), and then fires `on_loss(kind="flush_failure")`, which is a CRITICAL
`recorder.ingest_loss_rows` at `delta_gt 0` with no sustain.

This cannot happen under `scripts/deploy.ps1` (see R6). It happens if the new image is ever started
with a bare `docker compose up -d`, which AGENTS.md documents as a normal command. Worth one line
in the deploy note: **this batch must go out through `deploy.ps1`, not through `up -d`.**

### V15. `coverage` is unstamped too (adjacent, out of range)

`src/booksmart/websocket/history_api.py:924-930` has the same `keying="optional"` +
`product_stamped=False` shape as V2. `public.data_coverage` mixes products (measured: `ESU6`,
`NQU6`, `GC`, `ES`, `NQ`, and a literal `*`). I have not established whether desk-wide is intended
for coverage - it plausibly is - so this is an observation, not a recommendation. Pre-existing and
outside this range; mentioned per the rule on adjacent code, not proposed for deletion or change.

---

## REFUTED (9)

Each of these was a real candidate finding of mine that did not survive its own check.

| # | Candidate | Refuted by |
|---|---|---|
| R1 | Step 6 puts a new `KeyError` on the live emission path, after a budget slot is spent and before `save_signal` | `src/booksmart/signals/episode_emission.py:284` already calls `get_product_for_symbol(event.instrument)` inside the same `async with self._allocation:` block, ten lines **before** `to_signal()` at `:294`. Same registry, same lookup, same exception, and it was there before step 6. No new failure mode. |
| R2 | `created_at` lands NULL, because migration 0043 declares no server default while the model uses a Python-side lambda | PROBE 1, executed: `pg_insert(GateDecisionLogModel).values([row, row])` compiles with `created_at` present in the column list and `id` absent. SQLAlchemy 2.0.37 applies Python-side defaults per row on a multi-row insert. |
| R3 | `split_part(a.instrument, ':', 1)` matches nothing if attempts store a bare root | Live DB: `signal_attempts` and `signal_events` are always fully qualified (`GCZ6:COMEX`, `ESU6:CME`, `NQU6:CME`). |
| R4 | The `summarize_signal_events` join can fan out within one product | Live DB: zero within-product duplicate `signal_code` values. |
| R5 | The join is unbounded on `BdSignalModel.generated_at`, so a recurring `DDMMYY` code can mispair a year later | The code carries the year (`260826` = 26 Aug 2026). Recurrence is a century, not a year. |
| R6 | 0042/0043 unapplied against a live `alembic_version = 0041` is a deploy-ordering blocker | `scripts/deploy.ps1:527-579` is an explicit migration gate: it runs `alembic upgrade head` from the **freshly built image** and aborts the whole deploy with the live app untouched if it fails, and `up -d` is at `:585`, after it. Build -> migrate -> recreate holds. Both migrations are additive (`ADD COLUMN`, `CREATE TABLE`), so the `-Rollback` path at `:436` is also safe: the old image ignores a nullable column and an unread table. |
| R7 | `ALTER TABLE pattern_episodes ADD COLUMN` takes chunk-wise locks on a large hypertable at deploy | Live DB: `pattern_episodes` is `relkind = 'r'`, a plain relation, absent from `timescaledb_information.hypertables`, 1,689 rows. `ADD COLUMN` with no default is metadata-only in PG11+. |
| R8 | `ledger_gate_decisions` lands in a different schema from where the ORM writes it, because the 0043 DDL is unqualified | No model in `src/booksmart/core/models.py` declares a `schema=`; `ledger_gate_decisions` (`:322`) sits alongside `pattern_episodes` (`:279`), which resolves to `public` today and works. The new table matches its neighbour exactly. |
| R9 | Gate-decision write volume is unbounded on the live path | Live DB: episode resolutions run ~370/day desk-wide across all three products (ESU6 307, GCZ6 150, NQU6 95 over three days). The gate write is bounded above by 2x that. `batch_writer.add` is a deque append, not I/O. |

---

## Mutation pass

36 mutants applied one at a time to an isolated `git archive` export of `adf4efaa` (the shared
working tree was never modified), each reverted after its run, against ten suites.
**27 killed, 9 survived**, 2 of the survivors equivalent.

| Mutant | Verdict |
|---|---|
| M01 revert step 6 (`to_signal` keeps the bare symbol) | KILLED |
| M02 `qualified_instrument` appends without splitting | KILLED |
| M03/M04 outcomes window/join scope removed | KILLED |
| M05/M06 outcomes scope ignores the argument | KILLED |
| M07 gate write folded into the outer handler | KILLED (3 failures - the separate try/except is load-bearing) |
| M08 gate write never called | KILLED (5 failures) |
| M09 seeding guard dropped on the gate write | KILLED |
| M10 `decay_half_life_s` filled from the neighbour | KILLED |
| M11 gate row labelled with the runner instrument | KILLED |
| M15/M16/M17 `observed` never set / dropped from the row | KILLED |
| M18/M19 closes and volume swapped (detector, runner) | KILLED |
| M20 `fresh_age_s` sign flipped | KILLED |
| M21 `abs()` dropped on `penetration_ticks` | KILLED |
| M22 gate row instrument taken from `decision.side` | KILLED |
| M24b `observed` body-aliases the argument | KILLED (31 failures) |
| M25 session counter narrowed to the contract | KILLED |
| M27 gate table key typo | KILLED (6 failures) |
| M28 migration 0043 wrong `down_revision` | KILLED |
| M29 `observed` shipped as TEXT not JSONB | KILLED |
| M30 `raw_conviction` dropped from the 0043 DDL | KILLED |
| M31 `threshold` shipped nullable in the 0043 DDL | KILLED |
| M35 gate table unregistered in `_TABLES` | KILLED |
| M12 `observed` aliased at open | **SURVIVED** -> V6 |
| M13 shared mutable default in the signature | SURVIVED (equivalent - the body copies) |
| M14 `_close` aliases `candidate.observed` | **SURVIVED** -> V6 |
| M23 `instr` bind dropped at the call site | SURVIVED (equivalent - `adf4efaa`'s own disclosed survivor; PROBE 2 confirms an unbound `text()` param raises `InvalidRequestError`, so the residual failure is a crash, not a wrong number) |
| M24 shared mutable default paired | SURVIVED (equivalent) |
| M26 emission label itself qualified | **SURVIVED** -> V7 |
| M32 migration 0042 downgrade no-op | **SURVIVED** -> V8 |
| M33 `conviction`/`raw_conviction` swapped | **SURVIVED** -> V3 |
| M34 gate write moved after `_arm` | **SURVIVED** -> V9 |

The kill counts stated in the green commits are consistent with this independent pass, including
`adf4efaa`'s honest disclosure of M4.

---

## Checked and CLEAN

- **The try/except placement on the live emission path holds** (dispatch priority 1). M07 dies with
  three failures: folding the gate write into `_flush_ledger`'s handler is caught. The docstring's
  two stated reasons are both correct - a fault would be mislabelled `episodes.ledger_failed`, and
  it would skip `_arm`. Further, `record_gate_decision` reaches only `batch_writer.add`, a bounded
  deque append with no I/O, so a database fault cannot reach the emission path at all. There is no
  path where the diagnostic write changes emission behaviour.
- **Migration/model DDL agreement is genuinely gated**, not merely present. M29 (JSONB -> TEXT),
  M30 (a column dropped from the DDL) and M31 (NOT NULL -> nullable) all die in
  `tests/episodes/ddl_reader.py`'s consumers, and M28 (wrong `down_revision`) dies on the chain
  link. This is the strongest part of the range.
- **`PREEXISTING_MIGRATION_TABLES` is correctly amended** at
  `tests/test_core_postgres_migration.py:38-39`. That gate checks 0005 coverage only; model-to-DDL
  agreement is `ddl_reader`'s job and it does it.
- **`ValueAreaAcceptanceEvent` really carries `consecutive_closes: int` and `volume_outside: int`**
  (`src/booksmart/core/types.py:575-576`), so the new runner call site is reading fields that exist,
  and M19 pins that they are not swapped.
- **`_flush_ledger` evaluates the gate regardless of the emission breaker**
  (`src/booksmart/episodes/runner.py:749-751`), so `ledger_gate_decisions` fills on all three
  products in the shipped-and-off state, which is what P5 needs. Confirmed against
  `_emission_enabled` being a callable rather than a snapshot (`:139`).
- **Schema placement** of the new table matches its neighbours (R8), and **table size and lock
  profile** at deploy are negligible (R7).
- **Suites**: 289 passed across the ten affected suites.
- Two sessions share this working tree. All mutation ran in an isolated export; **no source file in
  the repository was modified by this review.**

## Open questions

1. **V15** - is desk-wide the intended scope for the `coverage` history domain? If it is, the
   asymmetry with its seven siblings deserves a comment on the spec, because it currently reads as
   the same omission as V2.
2. **V4's scope** - was the one-sided `observed` sample a deliberate EI-5a boundary, or an
   oversight? The commit message does not say either way, and the answer changes whether V4 is a
   code fix or a documentation fix.
