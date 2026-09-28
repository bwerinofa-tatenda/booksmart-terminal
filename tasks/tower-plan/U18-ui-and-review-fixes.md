# U18: UI passes and review fixes

STATUS: PAUSED 2026-09-28T06:04:41Z. The operator stopped the planner ("yes stop the planner, commit all its done until now") and paused Tower for the week; the notes below are everything it wrote. No step, Premises row or Wording section exists yet.
LAST UPDATED: 2026-09-28T06:04:41Z by the dispatching session, at the pause. Before that, 05:39Z by the planner: Working notes (all designs, step order); its baselines were measured and held in its context, never written here, so a resume re-measures them.
TOOLS: PowerShell answered 2026-09-28T05:17Z, 05:24Z and 05:39Z (`git rev-parse HEAD` printed fd70f5295d9d75f2aed67802959ec8fc4817ae7d in the worktree, tracked tree clean); Bash returned empty on the same check.
DONE: the Working notes below, committed by the dispatching session at the pause.
NEXT: re-dispatch `opus-planner` to continue this file from its notes, reading `booksmart-tower-u17` at `fd70f529`. Add P6 accessibility row 7's clamp removal to its scope (ruled 2026-09-28, `tasks/operator-rulings.md`). First: re-measure the baselines, then re-read SignalBoard, PlacementSection, intel.css and the kit mock for find text, then write the opening, Premises, Wording and the steps.
DECIDED: scope as given by the dispatching session (port log DECIDED); designs in Working notes
OPEN: the step sections are not written yet

## Working notes

All citations are at `fd70f529` in `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower-u17`.

- F7: `src/booksmart/websocket/history_api.py:1599-1601` catches every exception in `_load_rows`, warns, and returns `[]`. `server.py:1347-1376` turns a raised exception into an `internal_error` reply, so re-raising makes MONITOR's request reject and the panel show its error state. Design: after the warning, re-raise when `domain_name in ("monitoring_alerts", "system_metrics")`. Red: one test in each of `tests/websocket/test_history_monitoring_alerts.py` and `tests/websocket/test_history_system_metrics.py`, a `HistoryApi` whose pg factory raises, asserting `get_history` raises.
- F5: `tests/test_monitoring_alert_write.py:129-143`. `record_feed_reconnect` (`src/booksmart/monitoring/service.py:1354-1383`) writes `float(len(self._reconnect_window))` with a 1800 s window, and `_RECONNECT_RATE_COUNT = 2`. One reconnect 40 min before `_T0` makes the lifetime count 3 and the window count 2, so a mutant writing the lifetime count fails. The first lone reconnect writes no row (window 1 < 2). Test-only commit, passes on the current code.
- F6: `alembic/versions/0048_monitoring_alerts.py:39-42` splits the index statement over two adjacent string literals. A reader in `tests/episodes/ddl_reader.py` joins adjacent literals then matches `CREATE INDEX IF NOT EXISTS <name> ON <table> (<cols>)`. Test-only commit.
- Unitless value: `frontend/apps/tower/src/monitor/format.ts` `formatAlertValue` uses `formatNumber` when `unitOf` is null, so `2` reads `2.0`. Design: a whole number with no unit goes through `formatCount`. Rejected: a named list of count and flag rules (goes stale; `db.pgdata_growth_gb_per_day` is unitless and fractional, so it must keep one decimal).
- F3: `monitor/alerts.ts:76-78` `isSharedRule`. Add the two `db.` rules by exact name.
- F2: only the Rithmic options feed writes `options.connected`; ES and NQ run CBOE (AGENTS.md "Two options paths"). Design: `OPTIONS_STATUS_ROOTS = ['GC']` and `rootsOf(metric, roots)` in `monitor/components.ts`, used by `useComponentReadings` asks and by the Options row; the kit mock drops the `options` reading for non-GC after the `.map`, so no rng draw moves.
- F1: `monitor/useMonitorAlerts.ts:50-73` asks one RANGE page per product and flags truncation when a reply is full. Design: page each product serially like `case/specialists/useSpecialistCycles.ts` `pageRange` (93-134), `MAX_PAGES = 5`, cursor `ts`, dedup by `historyRowKey`.
- Soft refetch: `useMonitorAlerts.ts:70-72` and `useComponentReadings.ts:77-79` publish `error` on any failure, including a soft refetch. Design: keep the last `done` result on a soft failure.
- Ruled out: re-opening any DECIDED item; paging LIVE (LIVE asks the newest 200, which is the question it answers).
- P1 row 8 (`aria-controls`): `DecisionPanel.tsx` has two root returns, so the call sites wrap it in `<div id={panelId}>` (from `useId`) rather than growing an `id` prop. `.gat-row .dec-panel` is a descendant selector and still matches. axe accepts `aria-controls` naming a missing id while `aria-expanded="false"`.
- P1 row 16 (crumb as `h1`): `frontend/packages/kit/src/styles/base.css` sets no heading reset, so an `h1` renders bold with a margin; `.tw-crumb` gains `margin:0;font-weight:400` to keep today's look.
- P1 row 4 (`.gat-list` becomes a `ul`): `padding:0` against the default 40 px indent, plus `list-style:none;margin:0`.
- SPECS finding 1 (RANGE badge): `CycleTimeline` gains a required `isRange` prop; `.on` only when `isLive && !isRange`; text `NEWEST` in RANGE; accessible names `Newest cycle` (RANGE), `Live, newest cycle` (LIVE), `Return to newest cycle` (history). Title left alone.
- P1 row 11 (cycle column name): a `cellWord(cell)` helper in `CycleTimeline.tsx` builds `long|short|neutral|no data|not built`, plus ` degraded` and ` mismatch`; the column label lists every row as `<label> <word>`.
- F1 shape: `const range = since === null || before === null ? null : { since, before }` so TypeScript narrows; LIVE keeps `Promise.all`; RANGE pages products one after another.
- Step order (one brief, one leg, one phase): F7, F5, F6, VAL, F3, F2, F1, SR, SP, CN, P1A, P1B, P6A.
