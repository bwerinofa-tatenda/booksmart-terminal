# Usage close-out, 2026-09-14: finish the important work before 90%

The weekly account usage stood at 80% and the operator expects 90% inside the five-hour run that
starts at 10:00Z. Every session finishes its important work, or parks the rest where a cold reader
can resume it, before then. The ruling: `tasks/operator-rulings.md`, "2026-09-14, the weekly usage
limit is close". 7b (booksmart-terminal-7b) coordinates; every session may edit its own row.

## STATUS

**STATUS:** RUNNING. Every reachable session has its triage in; the host-suite slots are below.
**LAST UPDATED:** 2026-09-14 15:58:51Z, pasted from `Get-Date`. c5's deploy finished; 7b's records
are on origin/main and 7b is finished. Earlier: 15:41:21Z, when D563 was pinned and the ATR
record was corrected; 15:32:59Z, the operator ruled decisions 2, 4 and
5, and 7b applied the caveat wording; 15:29:51Z; 15:07:11Z, 7b finished: check 5
ruled, both of its FINISH items closed. Earlier: 10:51:55Z, 7b's suite passed and its landing pushed; 10:42:32Z;
10:13:54Z.
**DONE:**
- The ruling recorded, and this file created, in the commit that carries this block.
- Messages to 75, c5, 9d and myspan-f1 between the 10:00Z reset and 10:12Z, with a scope correction
  to c5 and 9d (7b's landing also touches `src/booksmart/research/episode_outcomes.py` and
  `tests/research/`, not only `scripts/`). All four replied.
- 7b: the scoring review returned SHIP, its minors are fixed and verified, and the branch is on
  local main as `61ecb9fb` to `3aff7d72` (`tasks/signal-review-script-fixes-2026-09-14.md`). 9d was
  told at 10:37Z that the landing is on time, so 9d lands second and runs the combined suite. c5
  agreed at 10:38Z to 7b's suite running ahead of its 11:45Z slot; that suite started at 10:41:08Z.
- 7b: that suite passed (8146 passed, 1 skipped, pytest exit 0, ruff exit 0) and ended 10:45:53Z.
  The landing is pushed, origin/main at `81f79d43`, and between 10:48:04Z and 10:50:38Z 9d was sent
  that sha and c5 told the host is free. 7b's scoring item is finished; only the operator's check 5
  ruling is left, and it blocks the plan's close, nothing else.
- 9d reported its combined suite, on `ba-fade-promoted` merged with `81f79d43` in a throwaway
  worktree: 8180 passed, 1 skipped, exit 0, 10:49:55Z to 10:55:17Z, ruff clean. The host is free
  for c5. 9d's landing waits only on its close review; a fix there claims one more suite slot.
- 7b's two waiters, `btnas2o4x` and `b329mzsvy`, were killed by the harness on low host memory
  (about 1 GB free at 15:01:52Z) and their jobs were done by hand: nothing landed on main after
  `b7cdeff1` until 75's `c42e1466`, and the NQ read ran at 15:02Z and again at 15:07:27Z.
- 7b: the NQ read met its close condition (14:00Z row `front block 2026-09-14 (0 DTE)`), and
  `tasks/deploy-2026-09-12-live-gap.md` is CLOSED. The operator accepted the §5.4 containment probe
  as meeting scoring check 5 (D569, on my recommendation), so
  `tasks/signal-review-script-fixes-2026-09-14.md` and `tasks/signal-review-2026-09-13.md` are
  CLOSED. All in the commit that carries this line.
- c5 relayed the operator at about 15:07Z: usage is at 93%, so every session wraps up and starts
  nothing new, and c5 runs today's deploy once its p2 fixes and step 12 (migration 0047) are on main.
- 7b: the operator ratified c5's fact lines and narrative prompt (c5 acked at `7842b51d`) and picked
  7b's short caveat draft. The three `scripts/score_week_*.py` caveats now carry it: their three test
  files 38 passed, ruff clean, at 15:32:59Z. No full suite, because no test reads the strings, the
  host had 577 MB free and c5's deploy is next.
- 7b, 15:41:21Z: the operator pinned D563 with no trigger. Checking item 12 found it unbuilt, and
  found the ATR file's trigger wrong: the "heals" are backfill runs. Correction in
  `tasks/atr-null-daytime-2026-09-11.md` STATUS. Committed `b42d2b34` at c5's request so its
  dirty-tree gate passed; it shipped in c5's `434905ec` and is on origin/main (`3f0f4818`).
- c5 messaged at about 15:58Z that the deploy finished and is verified, which released 7b's hold.
**NEXT:** none for 7b. Its parked rows keep their resume pointers below. 9d and c5 own their rows.
**DECIDED:** the deadlines, the slots and 7b's triage are my recommendations under the ruling, and
stay mine.
**OPEN:** the operator decisions at the foot of this file.

## Deadlines

| When | What happens |
|---|---|
| 10:45Z | Triage in from every session (met at 10:13Z) |
| 13:00Z | Every item is finished or parked; nothing new starts after this |
| 14:00Z | Quiet: no leg is dispatched and no full suite starts; single reads only |
| Operator reports 87% | Park at once, whatever the clock says: write the checkpoint, commit, stop dispatching |
| 15:00Z | Outer bound of the run |

**Parking means** a tracked checkpoint and a NEXT that a cold reader can run. A leg killed with
nothing on disk is not parked. A running leg that can't finish before the stop gets its report
committed as it stands and a re-dispatch note, never a resume.

## Roster

| Session | Finish | Park | Host claims | Waiting on the operator |
|---|---|---|---|---|
| 7b | ~~Scoring-script fixes: phase review (due 11:30Z), fixes if any, land on main, one suite.~~ Done, pushed `81f79d43`. ~~NQ directive read at about 14:01Z, then close `tasks/deploy-2026-09-12-live-gap.md`~~ Done, closed. Plan closed on D569 | ~~D563 plan review~~ pinned by the operator, no trigger; ATR item 12, not built and its trigger corrected (see its file); the O-A recording | ~~One full suite after landing~~ Done | ~~Check 5 ruling~~ D569; ~~caveat wording~~ ruled, short draft |
| 9d | ~~ba-fade D565/D566: close-out review (one `opus-reviewer` leg since 10:09Z), a batched Muse fix brief if it finds blockers, merge `ba-fade-promoted` to main, ETA 12:30Z, hard stop 13:00Z~~ | Parked, branch pushed `692ea142`, lands after the deploy (relayed by c5 at about 15:12Z). DE-70 is already a row | One full suite at about 12:00Z, one more only if fixes land. No docker build, no deploy, and no DB write | Nothing |
| c5 | Mech calendar: p2 by 12:00Z, step 12 by 12:45Z; two max legs running | Per its plan's queue (`4c9cd4ba`) | Full suites at about 11:45Z and 12:40Z; no deploy | ~~Step 9 fact-line wording and the narrative SYSTEM_PROMPT~~ both ratified; ~~a mid-week deploy~~ ruled, c5 deploys |
| 75 | Week 37 Signal Desk, if the operator approves its §1 design in time to build by 13:00Z | Otherwise parks at `828eb3d6` | None | ~~§1 design approval~~ approved |
| myspan-f1 | Nothing open | | None | Nothing |
| ultraplan (cloud) | Can't reply to messages; not tracked here | | | |
| Remote Control sessions | Offline, unreachable | | | |

## Host: one full suite at a time

A full suite takes about four minutes (253 s on 7b's last run). Before starting one, check that none
is running, and wait if one is:

```powershell
Get-CimInstance Win32_Process -Filter "name='python.exe'" | Where-Object { $_.CommandLine -match 'pytest' } | Select-Object ProcessId, CreationDate
```

| Planned start | Session | Tree |
|---|---|---|
| ~~When c5's ends~~ 10:41:08Z, moved ahead by agreement with c5; passed, ended 10:45:53Z | 7b | main at `3aff7d72`, after the scoring landing |
| About 11:45Z | c5 | Calendar p2 |
| When 7b's ends, about 12:00Z | 9d | main plus ba-fade |
| About 12:40Z | c5 | Calendar step 12 |
| Only if fixes land | 9d | Its second run |

**9d and 7b land in either order.** 9d's `scripts/replay_ledger.py`, `score_ledger_output.py` and
`replay_episode_dedup.py` import `research/episode_outcomes.py`, which 7b's landing changes, so
**whichever lands second runs the full suite on the combined tree**. 7b tells 9d by 11:40Z whether
its landing is on time. If the phase review needs fixes that won't land by 12:00Z, 9d merges first
and 7b lands on top of it. **Settled:** 7b landed first and pushed `81f79d43`, so 9d lands second.

## 7b's triage, with reasons

| Item | Call | Reason | Resume from |
|---|---|---|---|
| Scoring-script fixes (D567, D568) | FINISH | Checks 1 to 4 met on the branch; only the review and the landing are left, about 90 minutes | `tasks/signal-review-script-fixes-2026-09-14.md` NEXT |
| NQ directive read | FINISH | One query after the 14:00Z directive | `tasks/deploy-2026-09-12-live-gap.md` NEXT (a) |
| D563 alert plan review | PARK | Three legs died without a verdict. Checkpoint 3 leans REJECT on two blockers, so the cycle left is review, fixes, re-review, implementation, suite and landing, about four to five hours | `docs/d563-autoheal-alert-plan-review.md` NEXT |
| ATR item 12 | PARK | Blocked on the `src/` hold. A mid-week deploy would also split the week the 09-19/20 review scores | `tasks/atr-null-daytime-2026-09-11.md` NEXT |
| O-A after figure | PARK, recording only | The probe needs no session: `booksmart-probe-oa` starts itself at 21:50Z and exits about 23:05Z. Any session records it within 7 days, the `public.heatmap_columns` retention | `tasks/heatmap-price-per-row-2026-09-10.md`, steps 3 to 5 |

## Decisions waiting on the operator

1. ~~**Scoring check 5, prediction 3.** The live run refuted prediction 3 as worded, while a direct
   probe explains every false row. Accepting the probe as meeting check 5 changes what done means,
   so it needs a ruling and an `**AMENDED:**` line. I recommend accepting it. It blocks the plan's
   close, not the landing.~~ Ruled: accepted, D569.
2. ~~**The weekly pages' caveat wording** (`9b6c590a`, corrected by the review's F1 in `3aff7d72`).
   It states the rule and nothing else; the operator may reword it. Not blocking.~~ Ruled: reword,
   to 7b's short draft, which the operator picked. 7b applies it to the three scripts.
3. ~~**A mid-week deploy of c5's landings.** It moves the D506 review boundary for the 09-19/20
   review. No session deploys in this window without a ruling. c5 reported, before 7b's 10:36Z ack, that
   step 12 carries alembic migration 0047 (down_revision 0046), so the first `deploy.ps1` after
   step 12 lands also applies that migration. c5 sends the step 12 landing sha when it lands.~~
   Ruled: c5 deploys (relayed by c5 at about 15:07Z). c5 shipped `434905ec`, alembic at 0047,
   product containers started 15:54:20Z; record in `tasks/mech-calendar-plan-2026-09-08.md` NEXT (l).
4. ~~**75's Week 37 Signal Desk §1 design.** Gates 75's finish by 13:00Z.~~ Ruled: approved, at
   about 15:15Z to 75.
5. ~~**c5's step 9 fact-line wording and narrative SYSTEM_PROMPT.** Not blocking.~~ Ruled: both
   ratified as they stand, 15:29Z to 7b.
6. **Standing, not for this window:** the D506 amendment; O3 and O9 unbuilt; D563's open items
   (a reboot without a sign-in pages nobody, the live test page, the page wording).
7. **Report usage at 87%**, so every session parks before 90%.
