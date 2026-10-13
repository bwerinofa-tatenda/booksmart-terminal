# Bias: SAST clock, chime-lead run, DeepSeek-first (2026-10-13)

**STATUS:** done, awaiting the operator's deploy word
**LAST UPDATED:** 2026-10-13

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

**NEXT:** the deploy is the operator's own, taken in words 2026-10-13: after the market
closes at 23:00 local they will deploy (backend ships at the rebuild, the card at
`scripts/deploy.ps1`). Either order is safe — the card's overdue window
(close+2,190 s) exceeds both trigger times, so no false "no answer yet" appears
while only one side is live. **What to expect at 23:00 local (17:00 New York):**
the restarted service arms the 30m frame to 17:29 New York (23:29 local), so the
first chime-lead run answers the day's last 17:00 close — the same break-bell
behaviour the backend tests pin. At the operator's 2026-10-07 ruling the same
rhythm is expected for the 4h frame (22:02:30 New York) and the session frame
waits for a scheduled session open.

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
