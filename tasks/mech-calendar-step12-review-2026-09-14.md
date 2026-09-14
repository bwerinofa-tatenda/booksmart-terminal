# Review: mech-calendar step 12, the narrative shadow envelope

```
STATUS: complete, closed by the dispatcher (session c5) at 2026-09-14T15:27Z; the leg died on the session limit, and `## Dispatcher close` at the end is the dispatcher's, not the reviewer's
LAST UPDATED: 2026-09-14T11:22Z  Mutation pass 1 complete (M1 survived, M3a-M23 all killed, control 68 passed
              first and last, dry worktree porcelain empty at the end); M2 re-run alone after a harness defect
              (survived, so F4 is confirmed); red-state checks of 4b28ed6f and 341963c8 run and recorded; batch 2
              (M24-M27) written below BEFORE any of it is applied, count-checked only. Host clock read 11:18:19Z.
TOOLS: Bash DEAD (every call returns "ENAMETOOLONG: name too long, uv_spawn", nothing spawns).
       PowerShell WORKS: unique side-effect file s12-ps-568693f9 written and read back by content;
       git rev-parse in the dry worktree returned e3f24b41eb94be5abf9c5622865030d7d6fd7ad3 (re-read 11:18:19Z).
       Read/Grep/Glob/Write available. Edit tool DISABLED in this session, so the report is rewritten whole.
       No Codex, no Fable (brief: single leg, D252).
LEGS: opus: in progress (single strong leg at max, D252). codex: not dispatched, per brief (gone since 2026-09-12).
CONFIRMED: F1 (measured), F2 (serialization and reachability driven; Postgres refusal is mechanism from the
           Postgres docs), F3 (driven), F4 (measured, mutant M2 plus seam probe)
OUTSTANDING: apply batch 2 (M24-M27); record results (a survivor becomes F5); cull; verdict; final porcelain.
NEXT COMMAND: PowerShell:  python "<scratchpad>\s12_mut_b.py"
  (it runs control first, M24-M27 each applied alone and restored in `finally` by SHA-256, control last, and ends
  with the dry worktree's `git status --porcelain`; results append to <scratchpad>\s12-mut-log.txt)
  <scratchpad> = C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad
```

Subject: `a2059a69..e3f24b41` on `mech-calendar-step12-dry` (prefactor `44aa04c6`; red/green
`4b28ed6f`/`50af3716`; red/green `341963c8`/`e3f24b41`). All citations are against `e3f24b41`.
This is a **single-leg review** (Opus 5 at max, D252). No second model ran.

Dry worktree: `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad\dry-step12`
(HEAD `e3f24b41`; `git status --porcelain` empty at 10:06Z, 10:17Z, 10:41Z, 10:53Z, 11:05:43Z before pass 1,
11:09:45Z after it, 11:13:42Z after the M2 re-run, and 11:18:19Z).

## Findings (verified)

### F1 [major] A flag-off row stores JSON `null`, not SQL NULL

- **Where:** `src/booksmart/core/booksmart_data_models.py:329` (`narrative_envelope = Column(JSONB, nullable=True)`),
  written through `src/booksmart/signals/repository.py:1053` (`narrative_envelope=narrative_envelope`, passed
  explicitly even when it is `None`), fed from `src/booksmart/ai/orchestrator.py:2874` and `:3203`
  (`narrative_envelope=brief_result.narrative_envelope`).
- **Breaking input:** any cycle where no narrative ran: the flag off (the default, so every production row),
  `brief_mode=shadow`, or any row whose `BriefGenerationResult` keeps the `None` default.
- **Mechanism, measured.** SQLAlchemy's `JSON`/`JSONB` defaults to `none_as_null=False`, which sets
  `should_evaluate_none=True`, so the ORM keeps an explicit `None` in the INSERT and the bind processor
  serializes it to the JSON text `'null'`. Probe P1 (`<scratchpad>\s12_p1_jsonnull.py`, run against the
  dry worktree's `src`, SQLAlchemy 2.0.37) printed:
  ```
  type JSONB none_as_null False should_evaluate_none True
  PG asyncpg bind(None) -> 'null'
  PG asyncpg bind(sqlalchemy.null()) -> None
  row: ('none', 0, 'text', "'null'", 1)      # cycle_id, narrative_envelope IS NULL, typeof, quote(), inputs_json IS NULL
  ```
  Probe P2 (below) reproduces it through the real cycle: every one of the 24 flag-off scenarios that writes a
  mech row reads back `ENVELOPE row[0] (0, 'text', "'null'")`, that is `narrative_envelope IS NULL` false, on
  both cycles and all three mech-writing modes. The seam probe (`s12_m1_probe.py`) read it a third way, through
  a live bias cycle on the control, first and last: `flag=False rows=1 raw_is_null=[0] typeof=['text']
  raw_head=['null'] orm_is_none_count=0`. The neighbouring `Text` column `inputs_json`, also passed `None` in
  P1, is a true SQL NULL. The Postgres bind processor produces the same `'null'`, so a Postgres row would hold
  `'null'::jsonb` (mechanism: same ORM persistence path, bind output measured).
- **Why it is wrong.** The step's own record says otherwise three times: the model comment at
  `booksmart_data_models.py:326-328` ("NULL ... on any cycle with the narrative off"), DECIDED (xxiii)
  ("a cycle with the flag off writes NULL") and DECIDED (xxviii) ("a flag-off cycle leaves the column
  NULL"). The plan's box chose JSONB so the column can be "queried in aggregate months later", and the step's
  own unit test warns that null-ness reads differently to SQL (`tests/ai/test_narrative_envelope.py:114`, "A
  missing key and a null key read the same to .get and differently to SQL"). With this defect,
  `narrative_envelope IS NOT NULL` and `count(narrative_envelope)` count every flag-off row as a narrated
  cycle, and the representation splits at the deploy: rows before 0047 are SQL NULL, rows after it are JSON
  null.
- **Why the tests pass, measured.** The flag-off wiring test (`tests/ai/test_mech_directive_wiring.py:1210-1214`)
  reads the column back through the ORM, whose result processor maps both SQL NULL and JSON `null` to Python
  `None`, so it cannot see the difference it was written to pin. Mutant M1 (the fix below) **survived, 68
  passed**, and it was already green at the red commit `341963c8`, where the column is empty on every cycle.
- **Smallest fix.** `narrative_envelope = Column(JSONB(none_as_null=True), nullable=True)` (DDL is unchanged,
  so migration 0047 stays as it is), and in the flag-off wiring test assert through SQL, for example
  `select(func.count()).select_from(StagingMechDirectiveModel).where(StagingMechDirectiveModel.narrative_envelope.is_(None))`
  equals 1. **Both halves measured:** that count is 0 on the control and 1 under M1, where the raw column reads
  `raw_is_null=[1] typeof=['null']`, and all 68 scoped tests still pass under M1, including
  `test_the_column_is_nullable_jsonb_in_both_places`. The alternative, passing `sqlalchemy.null()` from the
  repository when the argument is `None`, fixes the one writer but leaves the trap in the model.
- **Severity reasoning.** Major rather than minor because it defeats a recorded decision on every production
  row, the test written for exactly this property is structurally blind to it, and correcting it after
  deploy needs an UPDATE on production data (`... SET narrative_envelope = NULL WHERE narrative_envelope =
  'null'::jsonb`) with its own review, where correcting it now is one line. Nothing reads the column yet,
  which is why it is not a blocker.

### F2 [minor] Postgres JSONB refuses strings the SQLite tests accept, and one refusal costs the whole row

- **Where:** `src/booksmart/ai/orchestrator.py:2416-2425`, the rejected branch of `_narrate` records
  `prose=result.prose` and `reason=verdict.reason`; `src/booksmart/signals/repository.py:1030-1066` writes the
  envelope in the same single INSERT as the directive row, and `:1075-1077` swallows the failure and returns -1.
- **Breaking input:** a narrator reply whose JSON carries the escape `\u0000` or an unpaired surrogate such as
  `\ud800` in `prose`, or inside a `[[...]]` placeholder name (the validator's `unknown_placeholder:{name}`
  reason at `narrative_validator.py:39` copies the name verbatim, and `PLACEHOLDER = \[\[([^\[\]]*)\]\]` admits
  any non-bracket character). `json.loads` turns the escape into a real NUL or lone surrogate, and nothing in
  `parse_reply` (`narrative.py:140-160`) or `validate` (`narrative_validator.py:30-44`) refuses control
  characters.
- **Mechanism.** The engine serializer (`booksmart_data.py:41-49`, `json.dumps(obj, default=str)`, so
  `ensure_ascii=True` and `allow_nan=True`) emits them as the escapes Postgres refuses. Measured in P1:
  ```
  PG asyncpg bind(prose with NUL) -> '{"prose": "a\\u0000b"}'
  PG asyncpg bind(prose with lone surrogate) -> '{"prose": "a\\ud800b"}'
  PG asyncpg bind(nan price) -> '{"reference_price": NaN}'
  row: ('nul', 0, 'text', '{"version": 1, "prose": "a\\u0000b"}', 1)   # SQLite stored it
  ```
  **Driven through the real path in P2:** scenarios `nul_in_rejected_prose` and `nul_in_placeholder_name` on
  both cycles and both mech modes end `rejected` (`numeral`, and `unknown_placeholder:a\x00b`), and the
  SQLite row holds `"prose": "Buyers\\u0000 hold 1."` and `"reason": "unknown_placeholder:a\\u0000b"`.
  The Postgres JSON documentation states that `jsonb` rejects `\u0000` (it cannot be represented in
  `text`), requires surrogate escapes to pair correctly, and does not accept `NaN` or `Infinity` as JSON
  numbers (mechanism, from the docs; no database was contacted). SQLite, which the harness runs on through
  the `@compiles(JSONB, "sqlite")` shim at `booksmart_data.py:55-57`, stores all three.
- **What it costs.** The INSERT fails inside the repository's `try` (the flush at `repository.py:1066` is
  inside it), so that cycle's `staging_mech_directives` row is lost, not only its envelope, and the call
  returns -1. The loss stops there: `get_bd_session` hands each call its own session and rolls it back on
  error (`booksmart_data.py:139-154`), so no later write in the cycle inherits an aborted transaction (read).
  At `a2059a69` a rejected narrative still wrote the row. The delivered brief is unaffected, because
  `save_staging_market_brief` runs before the mech row and a rejected narrative delivers the mech digest.
  Whether a model emits those escapes is not measured. On the accepted path (a NUL in prose with no digit) the
  delivered content already carries the NUL into `staging_market_briefs` at `a2059a69`, which is step 11's
  surface; step 12 adds the mech row to what that reply loses.
- **What cannot reach JSONB (analytic, from the code):** `NaN`/`inf` in `reference_price` (guarded by
  `math.isfinite` and `> 0` at `narrative.py:203-208`), `datetime` (`reference_at` is `now.isoformat()` at
  `:217`), and `Decimal`, NumPy scalars or NaN in `bound_values` (`bound_values` returns `dict[str, str]`
  rendered by `_render` at `:85-90`, so a NaN becomes the string `"nan"`). The provider-failure envelope
  (`:190-201`) is a literal and cannot raise, so the outer `except` at `orchestrator.py:2430-2433` cannot
  itself raise out of `_narrate`.
- **Smallest fix.** Sanitize the free-text envelope fields before recording: drop `\x00` and replace unpaired
  surrogates (for example `s.replace("\x00", "").encode("utf-8", "replace").decode("utf-8")`) for `prose` and
  `reason`; or have the validator refuse control characters, which also protects the delivered brief on the
  accepted path.

### F3 [minor] A reply the quality guard refuses is recorded as `provider_failure`, with its prose dropped

- **Where:** `src/booksmart/ai/orchestrator.py:2402-2404` calls `_generate_brief_text_with_fallback`, whose
  default `response_validator=_brief_generation_quality_issue` (`:911`) runs `brief_output_quality_issue` on
  the raw reply and raises `ValueError` inside the attempt loop (`:831-837`); on exhaustion the chain raises
  `RuntimeError` (`:891-898`), which lands in `_narrate`'s outer `except` (`:2430-2433`) and writes the
  all-null `provider_failure` envelope.
- **Breaking input, driven in P2:** scenario `guard_between_and`, a well-formed JSON reply naming the right
  regime with prose `"Price rotates between and the value area."`. The envelope is
  `{"status": "provider_failure", "reason": null, "prose": null, "regime": null, "bound_values": null, ...}` on
  both cycles and both mech modes, and the narrator was called 3 times (6 in `mech_shadow`, where the brain
  reference draws the same reply). The same record comes back for `provider_raises`, a narrator that raised
  and never answered. The class the guard refuses is the degenerate-output family (`output_quality.py:258-320`:
  repeated tokens, repeated phrases, low diversity, runaway sentences, empty `()` placeholders), which is how a
  looping model fails.
- **Why it is wrong.** DECIDED (xxvi) sends an unparseable reply to `rejected` because "the provider answered
  and the model broke the output contract, and that is the denominator this record exists to count (3.12)".
  A guard refusal is that case: the provider answered three times and the model's output was refused. It is
  inside the letter of (xxvi)'s second sentence ("anything else that raises in the branch stays
  `provider_failure`") and against the reason (xxvi) gives, and the evaluation this record exists for cannot
  separate a dead provider from degenerate model output.
- **Not a delivery change.** P2's non-envelope lines are identical at `a2059a69` and `e3f24b41` for this
  scenario, including the call count, so the retry and the mech-digest fallback are step 11's and unchanged.
- **Smallest fix.** Keep the chain as it is (the retry is what lets a second attempt deliver prose), and in
  `_narrate` classify an exhausted chain whose last error is the guard's refusal as `rejected` with reason
  `quality_guard`. For example, raise a `ValueError` subclass at `:834` and, in the outer `except`, test
  `isinstance(exc.__cause__, <that subclass>)`. The refused text is not available at that point, so `prose`
  stays null. Or, if the record is to stay as it is, amend (xxvi) to say that `provider_failure` includes
  guard refusals, so the reader of 3.12's denominator knows.

### F4 [minor] No test ties `reference_at` to the cycle clock, and the regression DECIDED (xxiv) names passes

- **Where:** the cycle clock reaches `_narrate` at `orchestrator.py:2274-2276` (`mech_now`, parameter `now` at
  `:2388`) and is stamped at `narrative.py:217`. The gap is in the tests: `tests/ai/test_mech_directive_wiring.py:1143-1149`
  and `:1227-1234` assert `status` and `reference_price` and never `reference_at`, and
  `tests/ai/test_narrative_envelope.py:90-96` pins only that `envelope()` stamps whatever `now` it is handed,
  not which clock the orchestrator hands it.
- **Breaking input, measured.** Mutant M2 inserts `now = datetime.now(timezone.utc)` as the first statement
  after `orchestrator.py:2396`, which is a `datetime.now` inside `_narrate`, the exact design (xxiv) rejects
  ("`datetime.now` inside `_narrate` would stamp the directive's price late by the provider's latency"). All
  68 scoped tests pass. The seam probe under M2 read the row of a live bias cycle: `reference_at` is
  07:13:42.075591 ET against the same row's `inputs_json` `calendar_facts.as_of_et` of 07:13:42.061744,
  `REFAT_EQUALS_CYCLE_CLOCK=False`, while on the control, first and last, the two are equal to the
  microsecond. The drift is 14 ms here only because the harness's narrator answers at once; (xxiv) itself
  gives the production drift as the provider's latency, bounded by `_NARRATIVE_TIMEOUT_SECONDS`
  (`orchestrator.py:90`).
- **Why it matters.** The reference instant is what the scoring task anchors the envelope's 30- and 60-minute
  horizons on, and (xxiv) plumbs `mech_now` through two call sites for no other reason. M3a and M3b show the
  tests catch a missing clock (both killed); nothing catches a wrong one.
- **Smallest fix.** In `test_envelope_round_trips` and `test_the_shadow_cycle_row_carries_the_envelope`, assert
  that the envelope's instant is the row's own cycle clock:
  `datetime.fromisoformat(env["reference_at"]).astimezone(ET_TZ).time().isoformat() == json.loads(row.inputs_json)["calendar_facts"]["as_of_et"]`
  (`ET_TZ` from `booksmart.ai.mech_inputs`; `synth_inputs_json` serializes the `time` with `default=str`,
  `mech_inputs.py:530`, which prints the same form as `isoformat()`). The probe's version of that comparison
  is what reads True on the control and False under M2.

## Priority 1, the live path (recorded)

**Probe P2, driven, not read.** `<scratchpad>\s12_p2_equiv.py` imports `a2059a69`'s own
`tests/ai/test_mech_directive_wiring.py` as the harness for **both** trees, so the code under test is the
only difference, and runs each scenario on a fresh in-memory SQLite `booksmart_data` store. It was run once
with `PYTHONPATH=<scratchpad>\base-a2059a69\src` (a `git archive` of `a2059a69`'s `src`, the wiring test,
`config` and `skills`; `git diff --stat a2059a69 e3f24b41 -- config skills pyproject.toml` is empty) and once
with the dry worktree's `src` at `e3f24b41`. Both exited 0.

- **Scenarios, 68.** Flag off, 32: 2 cycles (`generate_specialist_live_bias` through the harness's
  `_run_bias_cycle`, and `generate_specialist_shadow_cycle`) x 4 modes (`llm`, `shadow`, `mech_shadow`,
  `mech`) x brain dimensions (code count, code count + 1) x `mech_dimensions_enabled` (off, on). Flag on, 36:
  2 cycles x 2 modes (`mech`, `mech_shadow`) x 9 narrator behaviours (accepted plain, accepted with
  `[[price]]`, rejected numeral, rejected unknown placeholder, unparseable, provider raises, quality-guard
  refusal, NUL in rejected prose, NUL in a placeholder name).
- **What is dumped.** The delivered snapshot (`brief_text`, `producer`, `parsed_brief`), every
  `BriefGenerationResult` field except latency and timestamps, the build flags, every row of every
  `booksmart_data` table through a raw `select *` (ids, `*_at` and latency masked, UUIDs and ISO timestamps
  normalized), the narrator's call count, and, on separate `ENVELOPE` lines, the result's envelope and the
  raw column (`narrative_envelope is null, typeof, quote`).
- **Result.** 1,282 non-envelope lines per tree, covering 30 delivered brief texts, 68
  `staging_market_briefs` rows, 60 `staging_mech_directives` rows and 36 call counts. The raw comparison
  differed in exactly two columns: `staging_mech_directives.inputs_json` (237 spans, every one inside
  `as_of_et`, the ET wall clock at run time, for example `"06:27:14.191617"` against `"06:26:38.079863"`) and
  `staging_signal_attempts.context_payload` (67 spans, every one in the gzip header's MTIME bytes). With 120
  `as_of_et` values masked and 60 payloads gunzipped and compared by body hash, **0 lines differ**
  (`s12_p2_compare3.py`, exit 0). `e3f24b41` adds 90 `ENVELOPE` lines and nothing else.
- **Result against row, measured.** `<scratchpad>\s12_p2_envcheck.py` over the `e3f24b41` dump printed
  `result-vs-row compared 28, mismatched 0; rows with envelope 60; flag-on results 18`, and no `KEYS` line.
  The dump has 30 `ENVELOPE result` lines, all from the live cycle (the shadow cycle's return exposes no
  `brief_result`): the 18 flag-on scenarios, and 12 flag-off ones, since the flag-off `llm` and `shadow` modes
  with the extra brain dimension dump no result. The 60 rows are 30 per cycle, 12 flag-off and 18 flag-on in
  each. So the 28 compared pairs are the 18 flag-on live scenarios plus the 10 flag-off live scenarios that
  dump both a result and a row. Every flag-on result envelope equals the envelope parsed back out of its row
  (xxv); the 10 flag-off pairs compare `None` with the row's JSON `null`, which is F1's blindness and proves
  nothing about SQL NULL. The shadow cycle's 18 flag-on rows are checked by key set and field values only.
  Every row envelope that is not JSON null carries the nine keys, and on SQLite in the plan's order; Postgres
  `jsonb` re-orders object keys on storage (mechanism, Postgres docs), which changes nothing a dict comparison
  or the set-based key test (`test_narrative_envelope.py:117`) sees.
- **So:** on every input the harness reaches, flag off or on, step 12 changes no delivered text, no
  `BriefGenerationResult` field but `narrative_envelope`, no call count, and no persisted column but
  `narrative_envelope`. What it does not cover, and how each is handled: the Postgres INSERT, whose column
  list now includes `narrative_envelope` (F1, F2, priority 2); production provider chains with alternates,
  which step 12's diff does not touch (analytic, from `git diff a2059a69 e3f24b41 -- src`, whose orchestrator
  hunks are the dataclass field, the `mech_now` parameter, `_narrate`'s envelope branches and the two
  persist kwargs).
- **Envelope outcomes at `e3f24b41` (from the same run):**

| Scenario | status | reason | prose recorded | calls (mech / mech_shadow) |
|---|---|---|---|---|
| accepted plain | accepted | null | the reply's prose | 1 / 2 |
| accepted `[[price]]` | accepted | null | `Buyers hold above [[price]].` (pre-substitution) | 1 / 2 |
| numeral | rejected | `numeral` | `Buyers hold above 2350.` | 1 / 2 |
| unknown placeholder | rejected | `unknown_placeholder:not_a_value` | the reply's prose | 1 / 2 |
| unparseable | rejected | `unparseable_reply` | null | 1 / 2 |
| provider raises | provider_failure | null (all keys null) | null | 3 / 6 |
| quality-guard refusal | provider_failure | null (all keys null) | null | 3 / 6 (F3) |
| NUL in prose | rejected | `numeral` | `Buyers\x00 hold 1.` (F2) | 1 / 2 |
| NUL in placeholder | rejected | `unknown_placeholder:a\x00b` | `Buyers hold [[a\x00b]].` (F2) | 1 / 2 |

  Every non-failure envelope carries `regime: "BALANCE"`, the full `bound_values` table and the `target`
  object, with `reference_price` 2350.0 on both cycles. Call counts are identical at `a2059a69`.

## Priority 2, migration 0047 and deploy order (recorded, no finding)

- **Against the plan box and the precedents (read).** `alembic/versions/0047_narrative_shadow_envelope.py:22-23`
  chains `revision = "0047"` onto `down_revision = "0046"`; `upgrade` (`:28-33`) is
  `op.add_column("staging_mech_directives", sa.Column("narrative_envelope", JSONB(), nullable=True),
  schema="booksmart_data")` and `downgrade` (`:36-41`) drops the same column from the same schema. That is the
  plan's name, type and nullability, and the same shape as 0046 (`options_snapshots.expiration_ledger`). The
  literal schema is DECIDED (xxii), a design call and not a finding; what keeps it honest is
  `tests/test_migration_0047_schema.py:45-46` and `:59-60`, which compare the table name and the `schema=`
  kwarg apart against `StagingMechDirectiveModel.__tablename__` and `__table__.schema`, the 0046/0033 guard
  that catches 0030's `"booksmart_data.<table>"` defect (mutant M21 applies that defect and is killed). The
  model column (`booksmart_data_models.py:329`) and the migration agree on nullable `jsonb`, so the DDL
  matches the model; F1 is in the ORM bind, not the DDL.
- **One head after landing (measured 10:57:58Z).** Over every local and remote-tracking ref, only
  `mech-calendar-step12` and `mech-calendar-step12-dry` carry a 0047, and both hold blob `2852b5ff`, the same
  as `e3f24b41`; `main` and `origin/main` (both `b7cdeff1`) end at 0046, whose blob `f5a8a963` is the one
  0047 was written against; no 0048 or 0049 exists on any ref. The Timescale migration harness takes its head
  from `ScriptDirectory` (`scripts/test_migrations_timescale.ps1:70-84`) and pins no column set on this table
  (`:247-262`), so nothing there moves.
- **The landing restore cannot revert main (measured 10:57:58Z).** `git rev-list --count a2059a69..main` is 45
  and `git log a2059a69..main --` over the eight scope paths is empty, so a whole-file restore of those
  paths onto `main` carries only step 12.
- **Old image against a migrated database, which is also the rollback case (analytic, from the code and a
  grep).** The deployed model has no `narrative_envelope`, so its ORM INSERT omits the column, which is
  nullable with no default and so reads NULL; entity selects list mapped columns only. The only `SELECT *` in
  `src` is `main.py:2942`, over `hedging_pressure`; the scripts that read this table name their columns
  (`scripts/score_directives.py:67`, `scripts/signal_review_dossiers.py:155`,
  `scripts/replay_mech_directive.py:84`). Nothing in `src` calls `create_all` (0 matches), and the app has no
  startup revision check, so an image rolled back behind 0047 keeps running. On Postgres 11 and later, adding
  a nullable column with no default is a catalog change with no table rewrite (mechanism, Postgres docs), and
  `staging_mech_directives` is not a hypertable; 0044 already added `inputs_json` to it and shipped.
- **New image against an unmigrated database (read, not run).** Every mech INSERT then names a missing column,
  so each row is lost to the repository's `except` (-1) and entity selects on the model fail. The deploy path
  cannot produce that state: `scripts/deploy.ps1:572-573` runs `alembic upgrade head` from the freshly built
  image, `:575-577` exits 1 on failure with "The live app is UNTOUCHED", and only then come `Swap-SpaDist`
  (`:583`) and `up -d` (`:585`). A hand-run `up -d` that skips the script would do it, which is true of every
  additive migration in this repo and not specific to step 12.
- **Not measured, and it matters:** the production database's current revision. It was not read, because the
  brief forbids a database. The inference that it is at 0046 rests on the last deploy having passed the
  migration gate (analytic).

## Priority 3, the envelope contract and every exit (recorded, no new finding)

Exits of `_narrate` (`orchestrator.py:2383-2442`), each traced to its envelope and its delivered text:

| Exit | What raises or returns | Envelope | Delivered | Evidence |
|---|---|---|---|---|
| accepted | `validate` accepts (`:2413`) | `accepted`, reason null, prose pre-substitution (`:2427-2429`) | substituted prose + mech block (`:2426`, `:2436-2442`) | driven, P2 |
| validator refusal | `verdict.accepted` false (`:2414`) | `rejected` + the validator's reason (`:2416-2425`) | mech digest | driven, P2 |
| non-JSON or non-object reply, or a missing or non-text field | `parse_reply` raises `ValueError` (`narrative.py:146-157`; `JSONDecodeError` is a `ValueError`) | `rejected`, `unparseable_reply`, prose null (`:2407-2412`) | mech digest | driven, P2 (`not json`); the other arms analytic |
| provider raises | chain exhausts, `RuntimeError(...) from last_error` (`:891-898`) | `provider_failure`, all keys null (`:2430-2433`) | mech digest | driven, P2 |
| quality guard | `ValueError` in the attempt loop (`:831-837`), then exhaustion | `provider_failure` | mech digest | driven, P2 (F3) |
| slot budget | `SlotBudgetExhausted(RuntimeError)` via `_budget_exhausted(...) from last_error` (`:882-885`) | `provider_failure` | mech digest | analytic |
| timeout | `asyncio.timeout(_NARRATIVE_TIMEOUT_SECONDS)` (`:2401`) converts its own cancellation into `TimeoutError` | `provider_failure` | mech digest | analytic (asyncio mechanism) |
| cancellation from outside | `CancelledError` is a `BaseException`, not caught by `except (Exception, TimeoutError)` (`:2430`) | none; it propagates | none, as at `a2059a69` | analytic, H4 |
| `envelope()` itself raising | would be inside the `try`, so `provider_failure` | n/a | n/a | analytic, H7: not reachable |

Against the key table and DECIDED (xxii)-(xxxi):

- **All nine keys on every status:** measured on 60 rows by the envcheck above, and pinned by
  `tests/ai/test_narrative_envelope.py:112-117` as a set. `version` is `ENVELOPE_VERSION = 1`
  (`narrative.py:168`).
- **`reason` null unless rejected:** the accepted call passes none (`orchestrator.py:2427-2429`), the failure
  envelope is a literal null (`narrative.py:194`).
- **`prose` pre-substitution:** the accepted envelope takes `result.prose` (`:2428`) while substitution builds
  `content` separately (`:2426`); P2's `[[price]]` scenario records the placeholder intact.
- **`regime` from the directive, never the reply:** `narrative.py:214`.
- **`bound_values` as values:** `dict(bound)` (`:215`), a copy of the code's own table of rendered strings.
- **Reference both or neither, finite and positive only:** one `valid` gates both (`:203-208`, `:216-217`),
  and `reference_at` is `now.isoformat()`, a string, so the result envelope equals the row (xxv), measured in
  the envcheck. The guard has no `bool` exclusion by design (xxviii), and `SynthInputs.price` is declared
  `float | None` at `mech_directive.py:318`, as (xxviii) says.
- **`target`** is the (xxv) literal (`:218-225`); the provider-failure envelope nulls it (`:200`).
- **(xxiii)** is broken on flag-off rows by F1. **(xxiv)** is wired as decided (priority 4) and unpinned by
  the tests (F4). **(xxvi)** holds for `parse_reply`; F3 is the guard case beside it.

## Priority 4, wiring (recorded, no finding)

Grep over `src` and `scripts` at `e3f24b41` finds exactly two `mech_override` construction sites, both passing
`"mech_now": cycle_now`: the live bias cycle `_build_specialist_bias_cycle` (`orchestrator.py:2760-2769`,
`cycle_now = datetime.now(timezone.utc)` at `:2662`) and the shadow cycle `generate_specialist_shadow_cycle`
(`:3092-3101`, `cycle_now` at `:2989`). The same `cycle_now` feeds the inputs snapshot (`:2703`, `:2750`,
`:3030`, `:3080`), so `inputs_json`'s `calendar_facts.as_of_et` is the same instant in Eastern time
(`mech_inputs.py:263`, `:301`). `generate_brief_result` hands `mech_now` to `_narrate` at `:2274-2276`, and
only its `mech_override` branch (`:2237`) reaches `_narrate`. Both cycles pass
`brief_result.narrative_envelope` into `_persist_mech_directive_row` (`:2865-2875` and `:3194-3204`); a
directive repair reassigns only `brief_result.content` and `parsed_brief` (`:2825-2826`), so the envelope
survives it. `generate_specialist_live_bias` is called from `main.py:4029`; `generate_specialist_shadow_cycle`
has no caller in `src` or `scripts`. P2's shadow-cycle scenarios confirm both cycles write the envelope, and
the seam probe confirms the live row's `reference_at` is the cycle clock on the control.

## Priority 5, test strength (recorded; batch 2 pending)

**Commit shape, measured** (`git show --numstat` per commit, 10:55Z):

| Commit | Role | Files |
|---|---|---|
| `44aa04c6` | prefactor | `src/booksmart/ai/narrative.py` 10+/6- only; no test file |
| `4b28ed6f` | red | `tests/test_migration_0047_schema.py` 87+/0- |
| `50af3716` | green | migration 41+/0-, `booksmart_data_models.py` 4+/0-; no test file |
| `341963c8` | red | `tests/ai/test_mech_directive_wiring.py` 171+/0-, `tests/ai/test_narrative_envelope.py` 117+/0- |
| `e3f24b41` | green | `narrative.py` 63+/0-, `orchestrator.py` 54+/8-, `repository.py` 4+/1-; no test file |

So the prefactor forced no test edit, both red commits only add lines (no existing assert was changed), and
neither green commit touches a test. The prefactor extracts `_snapshot` out of `bound_values` with the same
parse and the same `ValueError` fallback (`narrative.py:101-107`, `:121`), which is behaviour-preserving on
reading, and P2's unchanged `bound_values` on every flag-on scenario agrees. On the resilience axis, then, the
instrument measured nothing against the new tests, which is expected: the prefactor moved code the new tests
had not been written against yet. What the tests couple to is read below.

**Red states, measured** (each a `git archive` of the red commit expanded into the scratchpad, `booksmart`
confirmed to resolve into the archive, `PYTHONPATH=src`, file-scoped):

- `4b28ed6f`: `tests/test_migration_0047_schema.py` **5 failed in 0.37s**, exit 1. Four fail with
  `FileNotFoundError` on `alembic/versions/0047_narrative_shadow_envelope.py`, and
  `test_the_model_declares_the_column` with `AssertionError` (`narrative_envelope` absent from the model).
- `341963c8`: `tests/ai/test_narrative_envelope.py tests/ai/test_mech_directive_wiring.py` **25 failed, 38
  passed in 6.33s**, exit 1. All 15 unit tests fail with `AttributeError: module 'booksmart.ai.narrative' has
  no attribute 'envelope'`. Ten of the 11 new wiring tests fail, the first with `'BriefGenerationResult'
  object has no attribute 'narrative_envelope'` and the rest with `assert None == ...` against the row. The 37
  pre-existing wiring tests pass. The one new test green at red is
  `test_a_cycle_with_the_narrative_off_leaves_the_envelope_null`, as it must be, since the column is empty on
  every cycle before the step; it is a regression pin (M10 kills it) rather than a red test, and it is the
  test F1 shows is blind to SQL NULL.

**Size and private state (read).** The new tests carry no size marker, per (xxxi). No new assert reads a
private attribute; they assert through the persisted row (`_mech_rows`, an ORM select), the public result
field and the `envelope` function. There are two whole-object comparisons, the provider-failure envelope
(`test_mech_directive_wiring.py:1166-1176`) and the target (`test_narrative_envelope.py:80-87`), and in both
the whole object is the contract (xxv). The nine-key test compares a set, so it survives key re-ordering.

## Mutant log (old/new text recorded BEFORE each is applied)

Every mutant is applied only in the dry worktree, by `<scratchpad>\s12_mut.py` (batch 1, and M2's re-run by
`s12_mut_m2.py`) or `s12_mut_b.py` (batch 2, the same loop), which matches the old text exactly (translating
`\n` to `\r\n` if the file uses CRLF), refuses to apply unless it occurs the stated number of times, re-reads
the file to prove the new text landed, runs
`python -m pytest tests/test_migration_0047_schema.py tests/ai/test_narrative_envelope.py tests/ai/test_mech_directive_wiring.py -q -p no:cacheprovider`
with `PYTHONPATH=src` and `PYTHONDONTWRITEBYTECODE=1` from the dry worktree, and restores the original bytes
in `finally`, checked by SHA-256. A control run goes first and last. The seam each mutant attacks is what a
reader of the row or the result observes, not the line a test names. In the texts below, `⏎` marks a newline
and leading spaces are exact.

### Batch 1 (applied 11:05:43Z-11:09:45Z; M2 re-run 11:13:31Z-11:13:42Z)

| ID | File | Old text (exact) | New text (exact) | Count | Expected |
|---|---|---|---|---|---|
| M1 | `src/booksmart/core/booksmart_data_models.py` | `    narrative_envelope = Column(JSONB, nullable=True)` | `    narrative_envelope = Column(JSONB(none_as_null=True), nullable=True)` | 1 | survives (F1's blindness); probe must show SQL NULL |
| M2 | `src/booksmart/ai/orchestrator.py` | `        from .narrative_validator import validate⏎` | `        from .narrative_validator import validate⏎        now = datetime.now(timezone.utc)⏎` | 1 | survives if (xxiv) is unpinned; probe must show `reference_at` off the cycle clock |
| M3a | `src/booksmart/ai/orchestrator.py` | `                "mech_now": cycle_now,⏎` (occurrence 1 of 2, live cycle `:2764`) | `                "mech_now": None,⏎` | 2 | killed (live reference) |
| M3b | `src/booksmart/ai/orchestrator.py` | `                "mech_now": cycle_now,⏎` (occurrence 2 of 2, shadow cycle `:3096`) | `                "mech_now": None,⏎` | 2 | killed (shadow reference) |
| M4 | `src/booksmart/ai/orchestrator.py` | `                    "rejected",⏎                    directive,⏎` | `                    "rejected",⏎                    replace(directive, regime=result.regime),⏎` | 1 | killed (regime from the reply on a rejection) |
| M5 | `src/booksmart/ai/orchestrator.py` | `"accepted", directive, bound, inputs_json, now, prose=result.prose⏎` | `"accepted", directive, bound, inputs_json, now, prose=narrative.substitute(result.prose, bound)⏎` | 1 | killed (substituted prose recorded) |
| M6 | `src/booksmart/ai/orchestrator.py` | `"rejected", directive, bound, inputs_json, now, reason="unparseable_reply"` | `"provider_failure", directive, bound, inputs_json, now, reason="unparseable_reply"` | 1 | killed |
| M7 | `src/booksmart/ai/narrative.py` | `        and math.isfinite(price)⏎` | `        and True⏎` | 1 | killed (inf arm) |
| M8 | `src/booksmart/ai/narrative.py` | `        and price > 0⏎` | `        and price >= 0⏎` | 1 | killed (0.0 arm) |
| M9 | `src/booksmart/ai/narrative.py` | `        "reference_at": now.isoformat() if valid else None,⏎` | `        "reference_at": now.isoformat() if now is not None else None,⏎` | 1 | killed (both or neither) |
| M10 | `src/booksmart/ai/orchestrator.py` | `                    return mech_result⏎` | `                    return replace(mech_result, narrative_envelope={"version": 1, "status": "provider_failure"})⏎` | 1 | killed (flag off must not read as a failure) |
| M11 | `src/booksmart/ai/orchestrator.py` | `                narrative_envelope=brief_result.narrative_envelope,⏎` (16 spaces, shadow persist) | `                narrative_envelope=None,⏎` | 1 | killed |
| M12 | `src/booksmart/ai/orchestrator.py` | `⏎            narrative_envelope=brief_result.narrative_envelope,⏎` (newline then 12 spaces, live persist) | `⏎            narrative_envelope=None,⏎` | 1 | killed |
| M13 | `src/booksmart/ai/narrative.py` | `            "regime": None,⏎` | `            "regime": directive.regime,⏎` | 1 | killed (failure envelope leaks a regime) |
| M14 | `src/booksmart/ai/narrative.py` | `            "expected": _EXPECTED_DIRECTION.get(directive.bias),⏎` | `            "expected": None,⏎` | 1 | killed |
| M15 | `src/booksmart/ai/narrative.py` | `            "stratum": "neutral" if directive.bias == "NEUTRAL" else "directional",⏎` | `            "stratum": "directional",⏎` | 1 | killed |
| M16 | `src/booksmart/ai/orchestrator.py` | `        except (Exception, TimeoutError):⏎` | `        except ValueError:⏎` | 1 | killed (a provider failure must not cost the row) |
| M17 | `src/booksmart/signals/repository.py` | `                narrative_envelope=narrative_envelope,⏎` | `                narrative_envelope=None,⏎` | 1 | killed |
| M18 | `src/booksmart/ai/narrative.py` | `        "reason": reason,⏎` | (deleted: empty string) | 1 | killed (nine keys) |
| M19 | `src/booksmart/ai/orchestrator.py` | `            failed = narrative.envelope("provider_failure", directive, {}, inputs_json, now)⏎` | `            failed = narrative.envelope("rejected", directive, {}, inputs_json, now, reason="provider_failure")⏎` | 1 | killed |
| M20 | `src/booksmart/ai/narrative.py` | `        "bound_values": dict(bound),⏎` | `        "bound_values": {k: k for k in bound},⏎` | 1 | killed (values, not names) |
| M21 | `alembic/versions/0047_narrative_shadow_envelope.py` | `        "staging_mech_directives",⏎        sa.Column("narrative_envelope", JSONB(), nullable=True),⏎        schema="booksmart_data",⏎` | `        "booksmart_data.staging_mech_directives",⏎        sa.Column("narrative_envelope", JSONB(), nullable=True),⏎` | 1 | killed (0030's defect) |
| M22 | `alembic/versions/0047_narrative_shadow_envelope.py` | `sa.Column("narrative_envelope", JSONB(), nullable=True)` | `sa.Column("narrative_envelope", sa.Text(), nullable=True)` | 1 | killed |
| M23 | `src/booksmart/core/booksmart_data_models.py` | `    narrative_envelope = Column(JSONB, nullable=True)` | `    narrative_envelope = Column(Text, nullable=True)` | 1 | killed |

**Results, batch 1** (from `<scratchpad>\s12-mut-log.txt`; every `LANDED` line True except M2's first attempt,
every `RESTORED sha256 match True`, summary lines are pytest's own):

| Run | Verdict | Summary | Failing tests (the kill) |
|---|---|---|---|
| CONTROL-first | pass | 68 passed | none |
| M1 | **SURVIVED** | 68 passed | none (F1) |
| M2 | not run in pass 1 (harness defect, below) | | |
| M2 re-run | **SURVIVED** | 68 passed | none (F4) |
| M3a | killed | 1 failed, 67 passed | `test_envelope_round_trips` |
| M3b | killed | 1 failed, 67 passed | `test_the_shadow_cycle_row_carries_the_envelope` |
| M4 | killed | 1 failed, 67 passed | `test_envelope_regime_equals_the_directive_regime[True]` |
| M5 | killed | 1 failed, 67 passed | `test_envelope_records_no_digit_in_accepted_prose[Buyers hold above [[price]].-expected1]` |
| M6 | killed | 1 failed, 67 passed | `test_an_unparseable_reply_is_recorded_as_rejected` |
| M7 | killed | 1 failed, 67 passed | `test_an_invalid_price_gives_no_reference[inf]` |
| M8 | killed | 1 failed, 67 passed | `test_an_invalid_price_gives_no_reference[0.0]` |
| M9 | killed | 6 failed, 62 passed | all six `test_an_invalid_price_gives_no_reference` arms |
| M10 | killed | 1 failed, 67 passed | `test_a_cycle_with_the_narrative_off_leaves_the_envelope_null` |
| M11 | killed | 1 failed, 67 passed | `test_the_shadow_cycle_row_carries_the_envelope` |
| M12 | killed | 9 failed, 59 passed | the nine live-cycle envelope tests, from `test_envelope_round_trips` to `test_an_unparseable_reply_is_recorded_as_rejected` |
| M13 | killed | 1 failed, 67 passed | `test_provider_failure_is_recorded` |
| M14 | killed | 3 failed, 65 passed | `test_the_target_expects_the_direction_of_the_bias[LONG-up-directional]`, `[SHORT-down-directional]`, `test_the_target_is_declared_in_full` |
| M15 | killed | 1 failed, 67 passed | `test_the_target_expects_the_direction_of_the_bias[NEUTRAL-None-neutral]` |
| M16 | killed | 1 failed, 67 passed | `test_provider_failure_is_recorded` |
| M17 | killed | 10 failed, 58 passed | every wiring envelope test but the flag-off one |
| M18 | killed | 6 failed, 62 passed | `test_every_status_carries_all_nine_keys[accepted]`, `[rejected]`, and four wiring tests |
| M19 | killed | 1 failed, 67 passed | `test_provider_failure_is_recorded` |
| M20 | killed | 1 failed, 67 passed | `test_envelope_round_trips` |
| M21 | killed | 1 failed, 67 passed | `test_upgrade_adds_the_column_where_the_model_resolves` |
| M22 | killed | 1 failed, 67 passed | `test_the_column_is_nullable_jsonb_in_both_places` |
| M23 | killed | 11 failed, 57 passed | `test_the_column_is_nullable_jsonb_in_both_places` and ten wiring tests |
| CONTROL-last | pass | 68 passed | none |
| END | | `git status --porcelain` empty (11:09:45Z) | |

**Seam probe results** (`<scratchpad>\s12_m1_probe.py`; loads `e3f24b41`'s wiring test module from the dry
worktree as the harness, runs `_run_bias_cycle(_narrating(_Narrator(), narrative_enabled=...))` with the flag off
and on, each on a fresh in-memory SQLite store; `booksmart` resolved into the dry worktree on every run):

| Run | Column type | Flag off: `is null`, `typeof`, ORM `is_(None)` count | Flag on: `reference_at` ET vs `as_of_et`; result equals row |
|---|---|---|---|
| CONTROL-first and CONTROL-last | `none_as_null False` | `[0]`, `text` (`null`), 0 | equal to the microsecond (CONTROL-last 07:09:44.787634 both); True |
| M1 | `none_as_null True` | `[1]`, `null`, 1 | not printed (M1 does not touch it) |
| M2 re-run | `none_as_null False` | `[0]`, `text`, 0 | 07:13:42.075591 vs 07:13:42.061744, `REFAT_EQUALS_CYCLE_CLOCK=False`; True |

**M2's first skip was a harness defect, not a verdict.** Pass 1's landing proof required the old text's count
to fall by one, and M2's new text contains its old text, so the proof failed (`LANDED False ... old count now
1`) and the loop skipped M2 after restoring the file (sha256 match True). The first re-run at 11:13:05Z then
refused to apply, because its guard required `now = datetime.now(timezone.utc)` to be absent from the file,
and that statement already occurs twice elsewhere in `orchestrator.py`; it wrote nothing. The second re-run
(`s12_mut_m2.py`, v2) proves the landing by counts instead: new text once, old text once, the statement's
occurrences 2 to 3, the inserted line at 2397 directly after the `validate` import, the length delta exact.
It landed, 68 passed, the file was restored by SHA-256, and porcelain was empty at 11:13:42Z.

### Batch 2, the rejected and unparseable branches (recorded 11:22Z, count-checked at 11:18:19Z, NOT applied yet)

What batch 1 leaves open: the rejected and unparseable envelopes are asserted only on `status`, `reason`,
`prose` and `regime`, so nothing yet shows a test would notice those branches recording an empty
`bound_values` or no reference. Old-text counts from `s12_mut_b.py --check`: each 1, none overlapping its new
text.

| ID | File | Old text (exact) | New text (exact) | Count | Expected |
|---|---|---|---|---|---|
| M24 | `src/booksmart/ai/orchestrator.py` | `                    directive,⏎                    bound,⏎                    inputs_json,⏎` (20 spaces, validator-rejected call, line 2418) | `                    directive,⏎                    {},⏎                    inputs_json,⏎` | 1 | survives if rejected `bound_values` is unpinned |
| M25 | `src/booksmart/ai/orchestrator.py` | `"rejected", directive, bound, inputs_json, now, reason="unparseable_reply"` (line 2410) | `"rejected", directive, {}, inputs_json, now, reason="unparseable_reply"` | 1 | survives if unparseable `bound_values` is unpinned |
| M26 | `src/booksmart/ai/orchestrator.py` | `                    now,⏎                    prose=result.prose,⏎` (line 2421) | `                    None,⏎                    prose=result.prose,⏎` | 1 | survives if the rejected reference is unpinned |
| M27 | `src/booksmart/ai/orchestrator.py` | `"rejected", directive, bound, inputs_json, now, reason="unparseable_reply"` (line 2410) | `"rejected", directive, bound, inputs_json, None, reason="unparseable_reply"` | 1 | survives if the unparseable reference is unpinned |

_Results: not run yet._

## Refuted

- **H4, cancellation writes a `provider_failure` row or is swallowed.** `except (Exception, TimeoutError)` at
  `orchestrator.py:2430` does not catch `asyncio.CancelledError`, a `BaseException`, so it propagates out of
  `_narrate` and `generate_brief_result` exactly as at `a2059a69`, whose except tuple is the same (read with
  `git show` in the prior session); the persist call comes after the brief, so no row is written. Analytic.
- **H5, `NaN`, `inf`, `datetime`, `Decimal` or a NumPy scalar reaches JSONB through the envelope.** Guarded or
  rendered to strings; see F2's "what cannot reach JSONB". Analytic.
- **H6, a directive repair after an accepted narrative persists a wrong envelope.** A repair reassigns only
  `brief_result.content` and `parsed_brief` (`orchestrator.py:2825-2826`), so the envelope still records the
  narrative's own outcome, and `staging_market_briefs.directive_repaired` (`:2838`) records the repair. It is
  a truthful record of two separate events, not a defect. Analytic; P2's harness never fires a repair with
  the flag on.
- **H7, building the envelope raises and costs the brief.** `envelope()` runs inside `_narrate`'s `try`
  (`:2398-2429`), so a raise would give `provider_failure` and the mech digest, never a lost brief; and no
  reachable input makes it raise: `_snapshot` catches `ValueError` (`narrative.py:104-107`), `_dig` returns
  None on a non-dict (`:93-98`), `isinstance` runs before `math.isfinite` (`:205-206`), and `now.isoformat()`
  runs only when `valid` requires `now is not None`. Analytic.
- **H8, the deployed image breaks against a migrated database.** See priority 2. Analytic plus grep.
- **H9, two alembic heads after landing.** See priority 2. Measured 10:57:58Z.
- **H10, the new image runs against an unmigrated database.** A real failure mode, but the deploy path runs the
  migration first and aborts without touching the app. See priority 2. Read, not run.
- **H11, the landing restore reverts `main`.** See priority 2. Measured 10:57:58Z.
- **H12, flag-off changes to delivered text or persisted rows.** Driven in P2: 0 differing lines after masking
  one wall-clock field and gunzipping payloads.
- **H13, the new parameter or field shifts a positional caller.** Everything after `instrument` in
  `generate_brief_result` is keyword-only (`*` at `orchestrator.py:2213`), and every caller in `src` passes
  keywords (`websocket/server.py:1595`, `main.py:3959`, `orchestrator.py:972`, `:2378`, `:2770`, `:2784`,
  `:2850`, `:3102`, `:3115`, `:3181`); `narrative_envelope` is the last field of `BriefGenerationResult`
  (`:326`) with a default, and no `asdict` or `astuple` is taken of that class in `src`. Analytic plus grep.
- **H14, 0047 fails where the column already exists, since unlike 0044 it has no `IF NOT EXISTS`.** Nothing in
  `src` calls `create_all` (0 matches), so no process creates the column outside alembic, and 0046 shipped in
  the same shape. Analytic plus grep.
- **H15, a reply with a non-text field makes `validate` raise, so a broken output contract is recorded as
  `provider_failure` (F3's class).** `parse_reply` requires `regime`, `lean` and `prose` each to be a non-empty
  string and raises `ValueError` otherwise (`narrative.py:153-157`), which the inner `except` turns into
  `rejected`/`unparseable_reply`; `validate` therefore only ever sees strings. Read.
- **H16, Postgres `jsonb` key re-ordering breaks the result-equals-row contract (xxv) or a test.** Equality of
  the two envelopes is dict equality, and the key test compares sets (`test_narrative_envelope.py:117`); no
  new test compares key order. Read, plus the `jsonb` storage mechanism.
- **H17, F2's refused INSERT aborts a transaction later writes in the cycle share.** `get_bd_session` creates
  a session per call from the factory and rolls it back on error (`booksmart_data.py:119-122`, `:139-154`),
  and `save_staging_mech_directive` opens its own (`repository.py:1030`). Read.

## Open questions

_None yet._

## Dispatcher close (written by the dispatcher, session c5, 2026-09-14T15:27Z; not the review leg)

The review leg died on the session limit with batch 2 written and not applied. Under the operator's ruling of
2026-09-14 (plan DECIDED (m)) it is not re-dispatched, and the dispatcher ran the NEXT COMMAND above unchanged,
`python "<scratchpad>\s12_mut_b.py"`, 15:03Z to 15:05Z; the log is `<scratchpad>\s12-mut-log.txt`.

| Mutant | Edit in `orchestrator.py` | Scoped run | Verdict |
|---|---|---|---|
| CONTROL-first | none | `68 passed` | control |
| M24 | rejected branch binds `{}` for `bound` | `68 passed` | SURVIVED |
| M25 | unparseable branch binds `{}` for `bound` | `68 passed` | SURVIVED |
| M26 | rejected branch passes `None` for `now` | `68 passed` | SURVIVED |
| M27 | unparseable branch passes `None` for `now` | `68 passed` | SURVIVED |
| CONTROL-last | none | `68 passed` | control |

Each mutant landed with its old text counted 0 afterwards and was restored with a SHA-256 match, and the log
ends `END porcelain empty True`. The CONTROL-last probe read `REFAT_EQUALS_CYCLE_CLOCK=True`, so the code is
right and only the pins are missing.

**F5 [minor], a test gap, from the survivors.** No test pins the bound values or the reference price of a
rejected or unparseable envelope, and no test ties `reference_at` to the cycle clock on any envelope, so
dropping `bound` on either failure branch or `now` on either of them passes the suite.

**Verdict.** No blocker. **F1 [major]** (a flag-off row stores the JSON text `null`, so `IS NULL` misses it)
and the minors **F2**, **F3**, **F4** and **F5**, as recorded above and here.

**Disposition.** F1, F4 and F5 go into one GLM fix brief,
`tasks/mech-calendar-step12-review-fixes-brief-2026-09-14.md`, on `mech-calendar-step12` from `8c64c980`,
dispatched 2026-09-14T15:25Z (plan NEXT (l)). F2 and F3 are rows DE-74 and DE-75 in `docs/work-inventory.md`,
triggered before `AI_NARRATIVE_ENABLED` is ordered on; the flag is absent from production and defaults off, so
neither is reachable there. No second review runs. The dispatcher re-applies the `none_as_null` revert, M2 and
M24 to M27 on the fixed branch before landing, and each must be killed.
