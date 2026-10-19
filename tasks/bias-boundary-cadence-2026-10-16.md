# Bias: boundary-exact cadence, all frames (2026-10-16)

**STATUS:** deployed 2026-10-19 21:17Z (operator go in words: "deploy the changes that have not been deployed"); first live on-mark run (22:00Z) unchecked
**LAST UPDATED:** 2026-10-19 21:33Z

**DONE:**
- Backend red `ce786865`: tests/outlook rewritten to on-mark expectations; 29 failing,
  27 passing from the chime-lead and settle-only src.
- Backend green `c93410df`: `lag_seconds`, `PRE_CHIME_LAG_S`, `SETTLE_SECONDS` deleted in
  `outlook/schedule.py` (marks bind themselves); `outlook/facts.py` cuts at `ref_epoch`;
  outlook 199 passed; full suite 9,679 passed, 1 skipped; ruff clean; one-seam mutant
  (a 1 s lead on the mark comparison in `next_refresh`) killed by timeout, reverted.
- Frontend red `4d7936a2` (15 failing), frontend green `71e30b71`: `OUTLOOK_TRIGGER_S`,
  `CHIME_LEAD_S`, `OUTLOOK_SETTLE_S` gone from `intelTime.ts`; `nextRunAt` and
  `nextSessionRunAt` return the first mark ahead; `latestDue`'s 30m branch collapses to
  the 4h rule; the specialist strip's constant renamed `SPECIALIST_SETTLE_S` (value
  unchanged). `tsc -b` rc 0; vitest 200 files, 2,993 passed.
- D647 row appended to `docs/work-inventory.md`, highest-number check done (D646).
- Deployed 2026-10-19: `scripts/deploy.ps1 -Force` ran 21:15:34Z to about 21:19Z in the break and
  shipped `683985b8-dirty`. Image paths were clean (the empty `git status` over the Dockerfile's
  COPY paths plus `frontend services deploy`); `-Force` was only for four dirty docs/tasks files.
  Health gate passed on 5 containers, caddy edge check passed, `timescaledb` and `nats` stayed
  Running (no tape cost). Image `booksmart-booksmart` created 21:16:46Z; the six app containers
  created 21:16:58Z, started 21:17:14Z, 0 restarts. `outlook/facts.py` and `outlook/schedule.py`
  in the container match the tree by md5. All three products logged `outlook.schedule_armed`
  with `due_30m` 21:30:00Z, `due_4h` 02:00:00Z, `due_session` 22:00:00Z, which is the on-mark
  cadence. Deploy log: scratchpad `deploy-2026-10-19.log` of that session (not tracked).
- The recreate killed the bias replay in `booksmart-booksmart-1` at 125 finished runs (file intact,
  125 lines all parse, 0.36 USD). It was resumed 21:20Z from a fresh `/tmp/replay` copy: log line
  "125 already done, 8399 to run".
- Rollback: `.\scripts\deploy.ps1 -Rollback` (with `CADDY_DOMAIN` set in the same command) undoes
  this deploy, backend and `frontend/dist.rollback` together. Checked 21:21Z: `:rollback` on the
  four Python images is the 2026-10-14T04:32Z build.

- The 21:30:00Z mark produced no `outlook.run_completed` line on GC, as the code says it should:
  the candle 21:00-21:30 is inside the break, `schedule.is_scheduled_close` is false, so
  `due_runs` runs nothing and re-arms. The control is the same second's `specialist.half_hour_tick`
  with `reason=closed` on GC. Silence in the break is the healthy case, not evidence the tick fired.

**NEXT:** read the first live on-mark runs, which are the session run at 22:00:00Z (the market
opens into it) and the 30m run at 22:30:00Z (candle 22:00-22:30). Expect an `outlook.run_completed`
line stamped within a few seconds of the mark, not at 22:02:30 or 22:59. Read with
`cmd /c "docker logs booksmart-booksmart-1 --since 2026-10-19T21:59:30Z > f.txt 2>&1"` and grep
`outlook`; the same for `-es-1` and `-nq-1`. The stored row's `close_at` is the mark.

**Working-tree note:** `test_outlook_service.py` carried a pre-existing one-line edit
(the session-open tick test's event list `["session"]` → `["30m", "session"]`). The
committed assertion fails against shipped `src/`; the working-tree version passes. It is
absorbed into this task's red tests and reported to the operator.

**DECIDED:**
- Operator request of 2026-10-16: the auto-generate must run at the time horizon boundary;
  30m on the hour and half hour (e.g. 8:00 and 8:30), the same for 4h and session. The
  binding question was put to the operator with a question tool; they chose **freshest**:
  each boundary run answers the horizon that closes exactly at that instant (the 8:30 run
  answers 8:00-8:30; the 4h run at 10:00 answers 06:00-10:00; the session run at an open
  binds that open). This supersedes the chime-lead half of D646 (2026-10-13): the 30m run
  moves from close+1740 s to the mark itself, and 4h/session move from close+150 s to the
  mark.
- Every scheduled frame fires exactly at its mark and binds the mark. The lag concept
  leaves `outlook/schedule.py`: `lag_seconds`, `PRE_CHIME_LAG_S` and `SETTLE_SECONDS` are
  deleted, not kept at 0. `next_refresh` is the first mark strictly after now;
  `latest_close` is the newest mark at or before now.
- `outlook/facts.py` cuts a candle at its own end: `cutoff = ref_epoch` (was `ref − 150`).
  A run at a mark reads the candle ending at it; a candle closed earlier always reads with
  complete minute bars because the loader already stops at `ref − 60`. The loader's `ref − 60`
  and `indicators/candles/reader.py`'s SETTLE_SECONDS stay untouched: they serve other paths.
- The specialist strip's `cycleInForce` keeps its close+150 newest bound: that 150 is the
  candle payload's settle window (`indicators/candles/reader.py`), not the outlook cadence.
  `OUTLOOK_SETTLE_S` is renamed `SPECIALIST_SETTLE_S` for honesty; its value does not change.
- No catch-up logic is added for a restart inside a horizon: a process started after a mark
  misses that mark's run until the next mark, and the card shows its prior run with the
  stale suffix. Today's mid-window starts had the same skip except in the 150 s tail after
  a close; the missed-run window widens to one horizon. Accepted; not a default to extend.
- Deploy after the operator's go; the change is a live cadence change.

## Premises

| Claim | Label | Evidence |
|---|---|---|
| The 30m frame fires at close+1740 s and binds the previous half hour's close; 4h and session fire at mark+150 s | measured | `outlook/schedule.py:24-48`, D646 |
| The outlook service ticks at `min(armed)` and a tick at the armed time runs the due frame and re-arms via `next_refresh` | measured | `outlook/service.py:96-124` |
| `due_runs` treats an armed time equal to now as due; `next_refresh` needs a mark strictly ahead | measured | `outlook/schedule.py:68-88,117-131`; service tick tests |
| The loader reads bars only through `ref − 60`, so every bar of a candle whose end is at or before `ref` is a complete minute | measured | `outlook/loader.py:223-225` |
| facts.py cuts candles at `ref_epoch − SETTLE_S`, exact at the settle run's first trigger | measured | `outlook/facts.py:42,308` |
| The desk chime rings on :00/:30 local | mechanism | D646 premises; `desktop/src-tauri/src/chime.rs` |
| The specialist strip's close+150 window is a separate cadence concern from the outlook lag | mechanism | `intelView.ts:77-95` against `indicators/candles/reader.py:39` |

## Contract

1. Backend `outlook/schedule.py`: runs land on the mark for all three frames and bind the
   mark (30m: :00/:30 answering the just-closed 30m candle; 4h: 02/06/10/14/17/22 New York
   answering the block that closes there; session: the session opens, binding the open).
   Red tests first in `tests/outlook/test_outlook_schedule.py` and the tick tests in
   `tests/outlook/test_outlook_service.py`; one-seam mutation after green.
2. Backend `outlook/facts.py`: `cutoff = ref_epoch`. A candle is closed at its own end.
3. Frontend `intelTime.ts` / `intelView.ts`: trigger lags become the mark itself for 30m,
   4h and session; the 30m overdue walk converges to the 4h rule (`close + 7.5 min`);
   the specialist strip's settle constant is renamed, value unchanged.
4. Verified: `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check --no-cache
   src scripts tests`, `npx tsc -b`, full `npx vitest run` — output shown.
5. A D647 row goes to `docs/work-inventory.md` (highest existing number verified first)
   and this file records every decision in place.
6. Anti-goals: no change to the shell's chime or the specialist cadences, no
   BaseFeed/OptionsFeed touches, no .env writes, no reordering of the model chain, no new
   catch-up logic, no Telegram-facing wording change.

OPEN:
- deploy waits for the operator's go.
