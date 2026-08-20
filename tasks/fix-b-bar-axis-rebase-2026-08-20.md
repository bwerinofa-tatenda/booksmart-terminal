# Fix B - re-base `minute_bars` onto the opening edge

STATUS: IN PROGRESS - commit 2 (green backend) staged and verified, commit 3 (migration) next
LAST UPDATED: 2026-08-20, after commit 2's verification pass
DONE:
- Confirmed all 13 backend compensation sites against the files. Every claim from the agent sweep
  held. Two corrections to the plan came out of it, both recorded under DECIDED.
- `c140041` commit 1: `tests/test_bar_open_edge.py` (12 tests) plus `to_open_edge` added to
  `src/booksmart/feeds/historical.py` as the identity. 11 of 12 fail, each on its own assertion.
  `tests/feeds tests/test_backfill_orchestrator.py tests/test_minute_bars_migration.py` = 210 passed,
  so the addition is inert. Ruff clean.
- `6cb9911` commit 1b: three more tests driving the REAL `HistoricalBarFetcher` over a fake NATS.
  Found while writing the green change: `fetch_minute_bars` serves three bar kinds, and neither
  `tests/feeds/test_historical_fetcher.py` nor the heal test asserts on `bar.timestamp` at all, so
  the history-side conversion had no coverage. The heal test drives a STUB fetcher, so it would pass
  against a fetcher that returned Rithmic's label untouched. That is the half the migration rests on.
  Two fail red, the daily one passes as a control.
- `e76fee0` commit 1c: three tests for `BarReturnsProvider` and `BarRangeProvider`. Neither is in
  the plan's compensation list and both are on the live signal path. Each picks a window anchor from
  a wall clock (`floor - W + 60`, an axis compensation that has to come out) and judges staleness
  from a bar epoch (`now - epoch`, which has to gain the minute instead, or every configured
  `staleness_s` silently means 60 seconds less). Their own test files do NOT catch the flip: those
  fixtures build a series and read it back on the same axis, so a uniform shift cancels. Red at
  10.0 for 20.0, 0.0 for 50.0, and None for a value.
- Commit 2, the green backend change, is written and verified in the working tree, NOT yet committed.
  `to_open_edge` subtracts `period_seconds` behind the `_OPEN_EDGE_BAR_KINDS` carve-out; it is called
  at both decode consumers; all 13 plan compensations plus 9 sites the plan's sweep missed are out.
  Gates: full suite green before the last five fixes at 6048 passed / 27 skipped, ruff clean, and a
  13-mutant pass with **no survivors** (harness in the session scratchpad, `mutate.py`).
NEXT: commit 2, path-scoped, then commit 3. The commit is
`git commit -m ... -- src/booksmart/feeds/historical.py src/booksmart/feeds/bars/
src/booksmart/backfill/orchestrator.py src/booksmart/signals/geometry.py
src/booksmart/monitoring/service.py src/booksmart/indicators/liquidity/historical_levels.py
scripts/backfill_minute_bars.py scripts/calibrate_price_regime.py
scripts/replay_emission_decision.py tests/test_bar_open_edge.py tests/feeds/bars/
tests/signals/test_geometry_atr.py tests/signals/test_minute_bar_atr_sources.py
tests/test_backfill_orchestrator.py tests/test_tape_persistence_guard.py
tasks/fix-b-bar-axis-rebase-2026-08-20.md`, gated on the full suite currently running in background
task `bim1c24wv`. Commit 3 is `alembic/versions/0037_*.py`, rebuild-and-swap into
`minute_bars_pre0037`, **`data_coverage` NOT touched** (see DECIDED), plus a rehearsal assertion in
`scripts/test_migrations_timescale.ps1` beside `$barsComp` at `:124-125`.
DECIDED:
- `data_coverage` is **NOT migrated**, reversing section 3 of the plan, which called for a -60s
  `UPDATE` on the `minute_bar` rows. Three independent reasons, any one sufficient. (1)
  `CoverageTracker` never sees a minute bar: `capture.py` records coverage for `trade` (`:295`),
  `bbo` (`:307`), `options_trade` (`:335`) and `mbp` (`:480`) only, and nothing calls
  `write("minute_bars", ...)`, so `recorder/coverage.py:30` is dead configuration and the plan's
  citation of it is wrong. (2) The only writers are `orchestrator.py:291` and `:496`, and both emit
  WALL-CLOCK spans that are invariant under the axis change: the old `_present_minute_bar_spans`
  produced `(L1_old - 60, Ln_old)` and the new one produces `(L1_new, Ln_new + 60)`, which are the
  same instants. (3) `compute_gaps` subtracts coverage only to shrink the candidate set and the
  presence check is the real gate, so a mismatch cannot manufacture a false hole. A blanket `UPDATE`
  would therefore corrupt rows that are currently exactly right.
- Nine sites the plan's 19-site sweep missed, all now fixed and all mutation-killed where they carry
  behaviour: `returns.py:43,53`, `range_provider.py:42,47`, `geometry.py:306`, `feed.py:381`, the
  bars-age SQL in `monitoring/service.py`, the second `minute_bars` writer in
  `scripts/backfill_minute_bars.py`, and `_missing_marker_intervals`' leading edge.
- `scripts/backfill_minute_bars.py` carried a second defect found while fixing its axis: its `Bar(...)`
  omitted `source=`, which has no default, so the real write path would have raised `TypeError`. The
  block is guarded by `--dry-run` for every non-minute kind, so it has probably never run. Now
  `source="history"`, matching the `upsert_many(source="history")` two lines below it.
- `scripts/market_window.ps1:25` carries a comment naming the newest `minute_bars` row, which the
  migration moves to 20:59. **Left unedited on purpose.** The file is dot-sourced by
  `scripts/docker_autoheal.ps1:125` on a five-minute Scheduled Task, and a mid-edit read kills the
  run outright (measured 2026-08-15, two runs lost). A stale comment is not worth a torn read.
- `tests/signals/test_minute_bar_atr_sources.py`'s `_bucket` helper was re-based too. It laid its 15
  minute bars at `end - 840 .. end`, which on the opening-edge axis straddles two grid buckets and
  made its own docstring false. The suite stayed green because every assertion in that file is
  structural, which is exactly why it needed catching by hand.
- The red commit adds `to_open_edge` as a behaviour-preserving IDENTITY, so every test fails on an
  assertion rather than on an ImportError. Same shape as Fix A phase 1's `normalizeMinuteBarRows`.
  This is what makes the red state readable in git history rather than merely absent.
- The replay REQUEST window stays in the bridge's closing-edge terms; only the returned bar is
  shifted. So `feeds/bars/feed.py:283` `start_epoch = latest_epoch + 60` keeps its value and changes
  meaning, from the exact first missing label to a window that re-requests the newest held bar and
  continues. The overlap is one bar and the upsert absorbs it. Same principle already in the plan for
  `_missing_marker_intervals`, whose produced fetch spans are deliberately unchanged.
- Operator, 2026-08-20: execution is a **dark window**. Dedicated `pg_dump` of `minute_bars` first,
  product feeds stopped, migrate, restart. Zero writer race. This is also the repo's own recorded
  rule for compressed-chunk data migrations (`alembic/versions/0020_...py:17-24`).
- Operator, 2026-08-20: the pre-shift rows are **kept** as `minute_bars_pre0037`, not dropped.
  `scripts/pg_backup.ps1:86` excludes `minute_bars` and `deploy.ps1`'s rollback never touches the
  database, so this rename is the only rollback that exists.
- Operator, 2026-08-20: the live-table measurement is **blocked** by the permission classifier and
  comes from the operator. See OPEN.
- The conversion goes at the Rithmic decode boundary, not at the write sites. One helper,
  `to_open_edge`, applied at the two decode consumers. Reasoning in section 1 of the plan.
- The migration is a **rebuild and swap**, not an in-place UPDATE. `(T, I) -> (T-60, I)` is
  injective, so a fresh table has no PK collisions by construction, and reading a compressed
  hypertable is transparent so no decompress bracket is needed.
OPEN:
- The measured row and chunk counts, blocked on the operator running the psql probe. Only blocks the
  migration docstring (commit 3), not commits 1, 2, 4 or 5.
- Correction to section 8 of the plan, which called the heal loop the sharpest failure mode. It is
  not. `heal_gap_seconds` defaults to **120** (`feeds/bars/config.py`), so the constant 60-second
  phantom gap an unfixed `feed.py:277` would report does not clear the threshold and no replay
  fires. The real damage is that the threshold silently means 60 seconds less than it says, which
  only surfaces when someone tunes it. Still fixed, still tested, lower severity than written.
- Whether the trader and risk manual findings get re-run on the corrected RTH window. Section 7 of
  the plan. NOT mine - it is text a human reads as the product.
- `_HISTORY_SOURCE_CUTOVER` compares against a stored `minute_bars.timestamp`, which the migration
  shifts, so exactly one boundary minute (the row that becomes 2026-08-04 23:59) moves from the
  source-aware side to the grandfathered side. Immaterial, and it makes the constant literally
  correct: it now selects bars COVERING wall-clock time at or after the cutover. The constant is left
  alone and `tests/test_backfill_orchestrator.py` was updated to assert the new boundary. Recorded
  here so a later reader does not diagnose it as drift.
- The `backfill_vp` synthetic `trade_id` format changes, because `minute_epoch` moves with the bar.
  Existing rows keep their old ids. Recorded, not repaired - it is an id-format change, not a data
  corruption.

Full plan: `C:\Users\Tatenda Bwerinofa\.claude\plans\precious-nibbling-kahn.md`.
Diagnosis and the 13.9M-print evidence: `docs/chart-marker-bar-axis-diagnosis-2026-08-20.md`.
Fix A, which this supersedes and whose seams this deletes: D292, task
`tasks/chart-bar-axis-2026-08-20.md`.

---

## Commits

| # | Commit | Content | sha |
|---|---|---|---|
| 1 | red | backend tests pinning the opening-edge convention | |
| 2 | green | `to_open_edge` + its two call sites + 13 backend compensations removed | |
| 3 | migration | `0037`, its rehearsal assertion, and the `data_coverage` shift | |
| 4 | red | frontend tests moved back onto the opening-edge wire | |
| 5 | green | Fix A's two seams deleted, 9 call sites unwound | |
| 6 | record | `Dnnn`, diagnosis doc status, both task files closed | |

## Acceptance criterion

Re-run the diagnosis' own containment test after the deploy. A trade in minute `M` must land in the
bar labelled `M`, flipping the 99.4% column from `M+1` to `M`
(`docs/chart-marker-bar-axis-diagnosis-2026-08-20.md:61-76`).
