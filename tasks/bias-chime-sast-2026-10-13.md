# Bias: SAST clock, chime-lead run, DeepSeek-first (2026-10-13)

**STATUS:** done, deployed
**LAST UPDATED:** 2026-10-14

**DONE:**
- Backend red `49551214`: 19 failing tests pinning the chime lead; backend green
  `1047e020` (`lag_seconds`, `PRE_CHIME_LAG_S` in `outlook/schedule.py`); one-seam
  mutation (`PRE_CHIME_LAG_S + 1 s`) killed by 12 tests, reverted, 30 passed.
- Frontend red `26e63d96`: 54 failing tests pinning the SAST cards and the chime-lead
  cadence; frontend green `6e4a7dee` (`sastHm`, `OUTLOOK_TRIGGER_S`, the `latestDue`
  overdue rule, `wording.ts`).
- Full gates at green: pytest 9,679 passed, 1 skipped (405 s); ruff clean src+scripts+tests;
  `tsc -b` rc 0; vitest 200 files, 2,993 passed.
- DeepSeek verified live in the container through `models._chat` on `MODELS[0]`: `ok`.
- D646 row appended to `docs/work-inventory.md` (red/green shas, deploy state).

**NEXT:** none. Deployed 2026-10-14T04:52-04:56Z on the operator's go in words
(*"deploy these changes now"*, *"finish the deployment here"*): `scripts/deploy.ps1
-Force` shipped image `fc814a3a-dirty`, DB at head 0051, health gate and caddy edge
check PASSED, infra (`timescaledb`, `nats`) not recreated. The deploy took three
attempts: one build refusal on a transient `mcr.microsoft.com` TLS timeout (the
DNS probe read all-OK, retry succeeded), one tool-aborted run that had built the
images and recreated the containers but died before the dist swap, and the
convergent re-run that swapped the SPA and passed every gate.

Live evidence, read after the deploy:
- The served bundle (`frontend/dist/assets/index-TFpW7OMa.js`, mtime 04:52:36Z)
  carries the SAST strings; the previous bundle did not.
- All three products log `outlook.schedule_armed` with `due_30m` at
  bell-minus-one-minute (04:59:00Z; the 4h and session frames unchanged on
  close+150 s).
- The first chime-lead runs, read from `booksmart_data.outlook_runs`: ES, GC and NQ
  each fired at 04:59:00Z, bound the 04:30:00Z close, and answered with model
  `deepseek-v4.1-flash` (status `answered`, generated 04:59:30-05:00:41Z).
- Product restarts=1 with exit 0 is the recreate dance, not a crash; the ES
  "stale log" reading was the documented `docker logs` stale-capture trap, and a
  fresh `--since 3m` read 335 lines with the startup brief sent.

**DECIDED:**
- Scoped by the operator to: (1) bias-card times in SAST, (2) auto bias 1 minute
  before the chime, (3) DeepSeek V4.1 Flash first. Implementation was directed
  directly; no separate plan phase.
- The chime-lead lag binds the **30m frame only**. The 4h and session frames keep
  close+150s. Reason: re-anchoring 4h/session to bell-minus-60s would fire some of
  their runs before their own candle closes (e.g. the 02:00 4h close's bell trigger
  sits at 01:59), which breaks one-run-per-candle binding. "The auto bias" is the
  half-hourly cadence, which is the 30m frame's.
- SAST rendering is a fixed UTC+2 clock (`sastHm`), Africa/Johannesburg has no DST.
  Zone word becomes "SAST". The cycle-grid columns, the specialist strip, cell
  aria text, `viewingChip` and the static hints stay on the New York clock: the
  request names the bias section only, and those strings are the specialists'.
- The DeepSeek item is not a code change: the model is already first in
  `outlook/models.py`. Measured cause and the operator-side fix below.

## Premises

| Claim | Label | Evidence |
|---|---|---|
| The shell chime interval is 30 min, so bells ring at :00 and :30 local | measured | `%APPDATA%\com.booksmart.terminal\config.json` `sound.interval_minutes: 30`; `desktop/src-tauri/src/chime.rs` boundaries are multiples of the interval since local midnight |
| The operator's local clock is SAST, UTC+2, no DST | observed | operator's words, 2026-10-13 |
| DeepSeek V4.1 Flash is the first model of the outlook chain | measured | `src/booksmart/outlook/models.py:41` |
| Every DeepSeek call has failed with HTTP 400 "requires Global regions" since 2026-10-08, so the chain fell to Qwen | measured | psql over `booksmart_data.outlook_runs`, output in the reply: 480 of 489 Qwen-answered runs (last 7 d) carry the rejection; day counts 0 (Oct 6-7) then 108/154/12/167/43 from Oct 8 |
| Qwen answered most 30m runs for that reason, not by model order | measured | same query: 404 qwen vs 164 deepseek on 30m scheduled, 7 d |
| The 30m close marks are dense (:00/:30 every day) | mechanism | `schedule.py` `CLOSES["30m"] = range(0, 24*60, 30)` |
| Bell minutes (:00/:30) and 30m close minutes are on the same half-hour grid regardless of zone offset | mechanism | SAST = UTC+2, EDT = -4: both preserve :00/:30 minute-of-hour |
| The 30m trigger at close+1740 lands one minute before the next bell and binds the same close | mechanism | `next_refresh`/`latest_close` walk marks with a per-frame lag; 1740 = 1800 - 60 |

## Contract (unfrozen, worked under operator direction)

1. Backend: the 30m frame's scheduled runs fire at close+1740s (one minute before
   the half-hour bell) and bind the same `close_at` they bind today. 4h/session
   unchanged. Red tests first in `tests/outlook/test_outlook_schedule.py` and the
   tick tests in `test_outlook_service.py`.
2. Frontend: the bias section's clock text renders SAST and the "next run"/stale
   cadence line predicts close+1740 for the 30m frame, with stale re-anchored to
   the new trigger. Grid, strip, aria text unchanged.
3. DeepSeek: no code change; report the operator-side fix.
4. Anti-goals: no change to the shell's chime, no .env writes, no
   BaseFeed/OptionsFeed touches, no reordering of the specialists' provider chain.

OPEN:
- none
