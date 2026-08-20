# Fix B - re-base `minute_bars` onto the opening edge

STATUS: IN PROGRESS - commit 1 (red) landed, commit 2 (green) next
LAST UPDATED: 2026-08-20, after commit 1
DONE:
- Confirmed all 13 backend compensation sites against the files. Every claim from the agent sweep
  held. Two corrections to the plan came out of it, both recorded under DECIDED.
- `c140041` commit 1: `tests/test_bar_open_edge.py` (12 tests) plus `to_open_edge` added to
  `src/booksmart/feeds/historical.py` as the identity. 11 of 12 fail, each on its own assertion.
  `tests/feeds tests/test_backfill_orchestrator.py tests/test_minute_bars_migration.py` = 210 passed,
  so the addition is inert. Ruff clean.
- `<red1b>` commit 1b: three more tests driving the REAL `HistoricalBarFetcher` over a fake NATS.
  Found while writing the green change: `fetch_minute_bars` serves three bar kinds, and neither
  `tests/feeds/test_historical_fetcher.py` nor the heal test asserts on `bar.timestamp` at all, so
  the history-side conversion had no coverage. The heal test drives a STUB fetcher, so it would pass
  against a fetcher that returned Rithmic's label untouched. That is the half the migration rests on.
  Two fail red, the daily one passes as a control.
- `<red1c>` commit 1c: three tests for `BarReturnsProvider` and `BarRangeProvider`. Neither is in
  the plan's compensation list and both are on the live signal path. Each picks a window anchor from
  a wall clock (`floor - W + 60`, an axis compensation that has to come out) and judges staleness
  from a bar epoch (`now - epoch`, which has to gain the minute instead, or every configured
  `staleness_s` silently means 60 seconds less). Their own test files do NOT catch the flip: those
  fixtures build a series and read it back on the same axis, so a uniform shift cancels. Red at
  10.0 for 20.0, 0.0 for 50.0, and None for a value.
NEXT: commit 2, the green one. Make `to_open_edge` subtract `period_seconds`; call it at the two
decode consumers (`feeds/bars/feed.py:135` live, `HistoricalBarFetcher.fetch_minute_bars` history);
remove the 13 backend compensations listed in section 2 of the plan; fix the three docstrings that
state the closing-edge convention as fact (`feeds/bars/series.py:3-7` and its `Bar.epoch` field doc
at `:24`, `feeds/bars/feed.py:3-6`, `signals/geometry.py:141`); then update the affected Python test
files. Gate: `PYTHONPATH=src python -m pytest tests -q` must be 6018 passed, 27 skipped or better,
and `tests/test_bar_open_edge.py` must be 12 passed.
DECIDED:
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
