# Queue overflow fix F1: the batch feed consumer (plan)

```
STATUS: DEPLOYED 2026-10-04T09:47Z ON ALL THREE PRODUCTS, pushed (`468e3ea9`), reviewed (0 blockers, 1 major, 7 minors). C7 PASSED at 2026-10-04T22:05Z ON ALL THREE PRODUCTS: the new consumer is taking market events (DONE). What is left is Monday's cash-session measurement (NEXT). THE NEWS FIX'S DEPLOY (D625) RECREATED THE PRODUCTS AT 2026-10-05T00:47:13Z ON A NEW BUILD THAT STILL HOLDS THIS FIX; C7 WAS READ AGAIN ON THEM AT 00:55Z AND PASSED (DONE). A PEER SESSION'S DEPLOY OF THE SIGNAL REMOVAL (D627) RECREATED THEM A THIRD TIME AT 2026-10-05T06:06:57Z ON `dfc8d79a-dirty`, WHICH STILL HOLDS THIS FIX; C7 WAS READ AT 06:15Z AND PASSED (DONE, last entry). THE HOST WAS STARVED AROUND THAT DEPLOY, NQ'S FEED QUEUE REACHED 42,336 OF 50,000 WITH NO DROP, AND OPEN 11'S DIAGNOSIS TRIGGER FIRED (OPEN 12). Track A's deploy recreated the products at 11:36Z on images with the same filesystem layers, so this fix is unchanged in them, but A PLAIN `-Rollback` NO LONGER REMOVES IT (NEXT). The review's MIN-1 and MIN-2 are fixed by two tests (`cc1f3e6c`), and the contract is amended for the count. Go given 2026-10-04 (`tasks/operator-rulings.md`): implement and deploy; the implementer for this session is `sonnet-implementer-high` (Sonnet 5.5 at high). The contract is frozen.
LAST UPDATED: 2026-10-05T06:28:16Z (pasted), after the signal removal's deploy recreated the products, C7 was read a third time, and the host load was measured. Before that 2026-10-05T00:56:56Z, after the news fix's deploy recreated the products and C7 was read again, and 2026-10-04T22:07:56Z, after C7 passed, and 11:42:14Z, after track A's deploy moved the rollback tags, and 10:21:42Z, after the full suite passed on the second run. The planner's last stamp was 08:46:11Z; earlier stamps typed inside this file ran up to ten minutes ahead of the clock.
TOOLS: Bash returned empty for `git rev-parse HEAD` at 07:54Z; PowerShell answered 0842a8590462dd643e862a7ceab0324d12a7dc74 at 07:55Z and again at 08:45Z. PowerShell is the shell for this run.
DONE: the plan (`22d37bad`, with two wording fixes for the prose linter). The go recorded and the contract frozen (`6ee0b524`). The worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-queue-batch`, branch `queue-batch-consumer`, made from `6ee0b524`; baselines measured there: `tests/feeds` `207 passed`, the six-file command `130 passed`. The full-suite baseline on `main` at `f36be0b6`: `9049 passed, 1 skipped, 26 deselected`, exit 0. The three commits, cherry-picked from the worktree onto `main` in order: prefactor `53ad7a9e` (worktree `c7b9da8d`), red `848bf31d` (`ebe73aab`), green `d72b0042` (`f02e192f`). The implementer's report, written out by this session because the harness refused the leg's own `Write`: `tasks/queue-overflow-fix-2026-10-04/implementer-report.md`. Checked by this session against the commits: the three new files equal the plan's blocks byte for byte, the `nats_feed.py` and `main.py` diffs are the plan's text, the mutant script holds the plan's twelve mutants and each was killed by the test the plan names (C6), C4 is 0 lines over `e75700ce..d72b0042`, and `ruff check --no-cache src scripts tests` passes. `tasks/queue-overflow-fix-2026-10-04/callsite_check.py` added: it reads an installed `main.py` as a syntax tree and fails on the old tree (the control). The full suite on `main` at `d72b0042`: `9060 passed, 1 skipped, 26 deselected`, exit 0 (the baseline plus the eleven new tests). On Python 3.11.15, in a throwaway container made from the deployed image with no network and the source mounted read-only: the eleven tests `11 passed`; the probe `backlog 1024: turns=3`, `backlog 5000: turns=19` and `worst of 50 = 1`; `callsite_check.py` 6 of 6. The code review, `docs/queue-batch-consumer-code-review.md` (`opus-code-reviewer`, range `e75700ce..d72b0042`): 0 blockers, 1 major, 7 minors. The decision row D622 (`468e3ea9`), and the push (`origin/main...HEAD` was `0 0` at `468e3ea9`). Before the deploy: the commits since the running image on the Dockerfile's own paths were `53ad7a9e` and `d72b0042` only, nothing was dirty or untracked under an image path, `.env.prod` was older than every container, and the bridge was logged out for the Sunday maintenance. The deploy: `scripts/deploy.ps1 -Force`, started 09:45:55Z at `468e3ea9`, exit 0 at 09:49:35Z; health gate passed on five containers and the caddy edge check passed; the database was already at head (0048). Image built 09:46:57Z; the five app containers created 09:47:08Z to 09:47:09Z and started 09:47:25Z, caddy 09:47:29Z; restart count 0 on all six at 09:50:48Z. The rollback images were the 2026-09-30T07:49:14Z build until 11:36Z; track A's deploy (D623) then snapshotted `:rollback` from the running containers, so `:rollback` is now this fix's own build (`468e3ea9-dirty`), and the build without the fix is the tag `8073c540-dirty` on each of the four Python images (measured 11:41Z: `:latest` and `:rollback` have the same 15 layers on all four, and `8073c540-dirty` differs). C3 in each of `booksmart-booksmart-1`, `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`: `python 3.11.15`, `backlog 1024: turns=3`, `backlog 5000: turns=19`, `worst of 50 = 1`; `callsite_check.py` 6 of 6 in each. The three product logs at 09:51Z: no traceback naming `stream_batched` or `idle_ticks`, `Feed consumer watchdog armed` once each, no `has taken no events`. One traceback, on NQ at 09:47:33Z: the Telegram library's first `get_updates` poll failed its TLS connect (`httpx.ConnectError`) eight seconds after start, inside the library's own retry loop, with no frame of this repo's code. It did not repeat in the next four minutes, a TLS connect to `api.telegram.org:443` from each product container succeeded at 09:52Z in about 390 ms, and ES and GC on the same image logged none; it isn't this change. The bridge after the recreate: `connected` 0.0 on all three products at 09:51Z, as it has been since 06:00Z, so each product logged `Startup recovery skipped: bridge not ready within 15s` and two `history.replay_timeout` lines; that is the maintenance, not the deploy. The follow-up: `sonnet-implementer-high` was dispatched at 09:51Z on `BRIEF-queue-batch-tests.md` in the worktree and returned at 09:53Z with one commit, `2c242a6e`, cherry-picked onto `main` as `cc1f3e6c`: two tests and one helper in `tests/feeds/test_idle_ticks.py`, 58 lines, the brief's text. Under mutant RA only the cancel test failed, and under RB only the timer test, which counted 1,024 timers (the leg's runs, not repeated here; `tasks/queue-overflow-fix-2026-10-04/implementer-report-tests.md`). On `main` at `cc1f3e6c`: `ruff check --no-cache src scripts tests` passes, and the thirteen tests pass on 3.11.15 in a throwaway container from the deployed image (`13 passed`). The contract carries its `**AMENDED:** D622` line for the count (`1080219a`). The full suite on `main` at `1080219a`: `9062 passed, 1 skipped, 26 deselected`, exit 0, on the second run (OPEN 10 has the first). C7, run by the scheduled wake at 2026-10-04T22:05Z, five minutes after the market reopened, on the containers created at 11:36:26Z (started 11:36:43Z, restart count 0 on each): PASSED on all three. The bridge first: `bridge`/`connected` and `feed`/`connected` were 1.0 in every one of the 23 rows of the last 15 minutes on ES, GC and NQ (`public.system_metrics`, read 22:05:32Z). The logs, `docker logs --tail 400` captured at 22:05:39Z: the newest line was stamped 22:05:10Z on GC, 22:05:17Z on ES and 22:05:24Z on NQ; six `large_trade.pipeline_observability` lines on each from 22:00Z, one a minute; and `tracker_trades_seen` in those lines rose from 0 at 22:00Z to 886 on GC, 1,219 on ES and 1,108 on NQ by 22:05Z, which is the consumer taking trades. `queue_overflow_drops` was 0 in every line. No traceback named `stream_batched` or `idle_ticks`, and no line said `has taken no events` (0 matches for the three strings across the three files). `feed`/`event_queue_depth` rows kept arriving, 23 in 15 minutes on each product: the depth peaked at 33 on GC and 23 on NQ after the open, stayed 0 on ES, and the newest reading was 0 on all three; `queue_overflow_drops` was 0 throughout. The tracebacks the three logs do hold are older than the open and none has a frame of the new consumer; OPEN 11 lists them. The recreate of 2026-10-05, by the news fix's deploy (D625, `scripts/deploy.ps1 -Force`, 00:46:03Z to 00:49:39Z, image `e0a415aa-dirty`): the three products were created at 00:47:13Z and started at 00:47:28Z, with restart count 0 at 00:53:14Z. The new build holds this fix: `git diff --stat 023585cf e0a415aa -- src/booksmart/feeds src/booksmart/main.py` prints nothing, and the read below is the consumer running. C7 read again at 00:55:39Z with the market open, `docker logs --tail 600` on each product: the newest line was stamped 00:55:31Z on GC, 00:55:26Z on ES, and 00:55:06Z on NQ; seven `large_trade.pipeline_observability` lines on each from 00:48Z; `tracker_trades_seen` rose from 50 to 165 on GC, from 79 to 506 on ES, and from 94 to 505 on NQ; `queue_overflow_drops` was 0 in every line; `Feed consumer watchdog armed` once on each; no traceback, no line naming `stream_batched` or `idle_ticks`, and no `has taken no events`. In `public.system_metrics` from 00:48:30Z: `connected` was 1.0 in every row on all three, `event_queue_depth` read 0 in every row, `queue_depth_max` peaked at 69 on GC, 41 on NQ, and 7 on ES, and `queue_overflow_drops` was 0. GC logged `Options snapshot queue overflow` twice at 00:48:03Z to 00:48:04Z (1 and 10 dropped of 100); that is the options snapshot queue at a start, a different queue, already in `docs/work-inventory.md`. The third recreate, by a peer session's deploy of the signal removal (D627, image `dfc8d79a-dirty`): the three products were created at 06:06:57Z and started at 06:07:15Z, the watchdog and the bridge were created at 06:06:54Z and caddy at 06:07:18Z, with restart count 0 (read by this session at 06:11Z to 06:15Z). The new build holds this fix: `git diff --stat e0a415aa dfc8d79a -- src/booksmart/feeds src/booksmart/main.py` prints nothing. C7 read a third time at 06:15Z with the market open, `docker logs --tail` captured to a file for each product: the newest lines were stamped 06:15:19Z to 06:15:54Z; seven `large_trade.pipeline_observability` lines on each; `tracker_trades_seen` rose from 113 to 711 on GC, from 173 to 1,891 on ES, and from 105 to 1,110 on NQ; `queue_overflow_drops` was 0 in every line; `Feed consumer watchdog armed` once on each; and no line named `stream_batched`, `idle_ticks`, or `has taken no events`. `bridge`/`connected` and `feed`/`connected` were 1.0 in every row. The feed queue did back up under host load in this window, without a drop; OPEN 12 has the numbers.
NEXT: NO AGENT OR JOB IS RUNNING. THE DIAGNOSIS RETURNED and its report is tracked: `docs/queue-bursts-diagnosis-2026-10-06.md`. Two causes. At the cash close (ES 114,025 and NQ 7,697 drops within about 17 s of 20:00Z) the input surges past what one loop thread consumes: measured surge, mechanism for the ceiling. In the session NQ fills when the host is starved (host CPU 94 to 95% and paging at 14:25Z to 14:36Z, measured), because its loop thread already uses 62% of a core on ordinary input against 27% on ES and 33% on GC; the later NQ bursts carry the same stored signature with no host counter (mechanism). Open: what loaded the host (a dashboard client connected to all three products 9 s before the first saturated round; whether that browser runs on this host is the operator's to say). **2026-10-06T09:22:33Z: the operator gave the go for the close-surge fix, implemented in this session's main thread; its spec and STATUS are `tasks/queue-surge-reserve-2026-10-06.md`, read that file's NEXT first.** No plan is written for the NQ headroom fix and none starts without a go. The leg ran on the operator's go ("ok start the diagnosis, use a token efficient approach", 2026-10-06, about 07:50Z): `opus-diagnoser` on the same brief, which now carries a section that keeps it cheap, reading this repo at the commit that holds this line, continuing the stub in `docs/queue-bursts-diagnosis-2026-10-06.md`. Whether it left a report: that file is larger than 818 bytes and its STATUS says complete. After it, the result goes to the operator; a plan needs its own go. Before that: THE OPERATOR STOPPED THE DIAGNOSIS LEG about a minute after it started (read 2026-10-06T07:41:26Z, pasted). It left a stub only, 818 bytes in `docs/queue-bursts-diagnosis-2026-10-06.md`, at its record search with nothing measured. It isn't dispatched again without the operator's word; the brief stays as written. What was dispatched at 2026-10-06T07:40Z: `opus-diagnoser` on `tasks/queue-bursts-diagnosis-brief-2026-10-06.md`, reading this repo at `5c849292`, read-only, on why the queue still fills on NQ in the session and on ES at the close. Its report goes to `docs/queue-bursts-diagnosis-2026-10-06.md`; `ls docs\queue-bursts-diagnosis-2026-10-06.md` shows whether it left one. The operator said "that can be done now" at about 07:38Z after I said I'd pick up the second queue fix next (register, 2026-10-06). After the report: a plan by `opus-planner`, and the plan ends the work until a go. Before that: one thing. The rollback, if Monday's reading calls for it, is still two steps from PowerShell at the repo root, because a plain `-Rollback` lands on a build that still holds this fix: first `foreach ($r in 'booksmart-booksmart','booksmart-booksmart-es','booksmart-booksmart-nq','booksmart-watchdog') { docker tag "${r}:8073c540-dirty" "${r}:rollback" }`, then `.\scripts\deploy.ps1 -Rollback` with `$env:CADDY_DOMAIN` set in the same command (the script stops without it). Since the news fix's deploy of 2026-10-05, `:rollback` is the build tagged `023585cf-dirty` (track A's, 2026-10-04T11:36Z; measured 00:53Z), and that two-step rollback now also removes the news fix's code. It runs no migration, so the database stays at `0049` with the releases on their true times, and it puts back the SPA of 11:36Z, which has D623 and no News switch. On that older build the four Medium releases in the store draw as High marks until their rows are deleted (`kind='econ_event' and impact='2'`), which is the operator's step (the news fix plan, "A rollback after P5"). That paragraph is one deploy out of date since 2026-10-05T06:07Z: the signal removal's deploy moved `:rollback` to the news fix's build, `e0a415aa-dirty`, on the four Python images and the bridge (image ids compared at 06:11Z), and `frontend/dist.rollback` is now the SPA of 2026-10-05T00:46:46Z. So a plain `-Rollback` today removes the signal removal only. The two-step rollback to `8073c540-dirty` removes this fix, the news fix's code, and the signal removal together, and it pairs that old Python build with the news fix's SPA; whether those two work together was not checked. The database stays at `0049` (read 06:28Z). The next deploy from any session moves `:rollback` again, so read the tags before using either route.
  1. Done 2026-10-04T22:05Z: C7 passed, and again at 2026-10-05T00:55Z on the recreated containers (DONE, last entry).
  2. THE DEPTH AND DROPS READING BESIDE THE BASELINE (D-9), read 2026-10-06T07:04Z by the dispatching session, reopened; `public.system_metrics`, `component='feed'`, 13:30Z to 20:00Z on 2026-10-05, 559 to 561 rows per product per metric. `event_queue_depth` averaged ES 22.3, GC 3.1, NQ 879.2 (2026-10-02, P25: 9,487.6, 9,810.5, 13,953.4) and peaked at ES 2,144, GC 268, NQ 50,000. `queue_overflow_drops` rose by ES 0, GC 0, NQ 57,255 (P25: 2,237,873, 916,266, 11,288,662). By the minute over 06:10Z to 22:00Z: NQ dropped in 6 minutes between 14:35Z and 20:00Z, 64,952 in all; ES dropped once, 114,025 in the 20:00Z minute, the cash close, which is outside the window above. So F1 cut the drops by more than 99% on every product and did not end them: NQ still pins the queue, and ES pins it at the close. No rollback is called for. What follows (a second fix for the two bursts, and tracks B and D) is not planned and waits for the operator. The probe ran (13:25Z to 14:39Z, 720 files in `open-2026-10-05`) and the tape-vs-alerts count is in `tape-vs-alerts-2026-10-05.txt` (ES 53 of 577, NQ 3 of 108, GC 0 of 6). The item as written: Monday 2026-10-05: the probe at 13:25Z (`powershell -File tasks\queue-overflow-diagnosis-2026-10-04\open-probe.ps1`), then after 20:00Z the cash-session depth and drops query beside the 2026-10-02 baseline (D-9), and `tasks/queue-overflow-diagnosis-2026-10-04/tape-vs-alerts.sql` with `-v from=2026-10-05 -v to=2026-10-06` (floor prints on the tape with no alert row; its header carries the run command and the three-session baseline). Check each container's `StartedAt` is before 13:30Z first. The dispatching session set two wakes for these at 22:12Z on 2026-10-04, one for 13:23Z (the probe) and one for 20:07Z (the two queries). They live only in that session and fire only while it is open and idle; if the session is gone, someone runs both by hand. Whether the probe ran shows as `ls tasks\queue-overflow-diagnosis-2026-10-04\open-2026-10-05`. OPEN 11's rule applies from 13:25Z to 20:00Z. Owners since the dispatching session closed, added 2026-10-05T12:20:27Z (pasted) by session `booksmart-terminal-0d`: session `booksmart-terminal-da` takes the probe at 13:25Z, and the reading of depth, drops, and feed age from `system_metrics` after 21:00Z, by its own message of about 11:58Z. Session `booksmart-terminal-0d` takes `tape-vs-alerts.sql`, on the operator's word of 12:20:11Z (`tasks/operator-rulings.md`, 2026-10-05). 0d has a wake for 20:07Z; it lives only in that session and fires only while the session is open and idle. The query's output goes to `tasks/queue-overflow-diagnosis-2026-10-04/tape-vs-alerts-2026-10-05.txt`, and whether it ran shows as an `ls` of that path. If the file is absent after 20:30Z, someone runs the query by hand. **Ran 2026-10-05T20:07:19Z (pasted), by session `booksmart-terminal-0d`:** tape prints and prints with no alert row for the cash session of 2026-10-05 are ES 577/53 (9.2%), NQ 108/3 (2.8%), GC 6/0 (0.0%); the output is in that file. The three product containers started at 2026-10-05T06:07:15Z, before 13:30Z, so the count covers the whole session, and the stored tape reaches 19:59:59Z on all three. The count is reported to the operator and to session da; reading it against the baseline is theirs, and this session starts nothing from it.
DECIDED:
- The ten items the dispatch locked stand unchanged.
- Three phases: prefactor, red, green (D-1 to D-12 below).
- Design: `NatsFeed.stream_batched(*, idle_seconds, clock)` reads the queue with `get_nowait()`, else `await queue.get()` under `asyncio.timeout`; `stream_with_idle_ticks(feed)` in the new `feeds/idle_ticks.py` uses it by `getattr`, and other feeds keep the pending-Task path. `stream()` and `BaseFeed` untouched.
- Bounds: 256 events or 10 ms counted from the loop's last turn, then `await asyncio.sleep(0)` (D-3).
- Target: 6.000 loop turns per queued event today in the container, at most 16 per 1,024 after (3 measured); quiet feed 6 turns to 1 (D-8).
- Review need check: needed, because the change reaches the live emission path on three products and its call site has no test; one `opus-code-reviewer` pass before the deploy (D-10).
- No flag, no shadow stage, no new setting (D-11).
- Deploy today with the market closed, not on Monday: mine (D298), and a change from the Monday timing I gave the operator earlier. The bridge has been logged out since 06:00Z for Rithmic's Sunday maintenance (`public.system_metrics`, `component='bridge'`, `metric_name='connected'`: 1.0 in the 05:00Z hour, 0.0 from 06:00Z to 09:25Z on all three products), so a recreate now costs no tape, and a Monday deploy would restart the three products with the market open. The cost is that the new path first runs at 22:00Z (OPEN 4); C3 and `callsite_check.py` in each deployed container cover the code and the call site, and C7 covers the running consumer.
- The review's findings (round one, no blocker), mine:
  - MAJ-1 (the count bound caps the consumer at 256 events per loop turn) ships as built. 256 is the bound with harness measurements behind it, and a higher one lets the consumer hold the loop about ten times longer per turn, which nothing has measured on the live loop. It is the first lever if the cash session still pins, ahead of D-4, and it is a contract amendment then.
  - MIN-1 (a stream that swallows a cancel passes the eleven tests) and MIN-2 (a timer per event passes them) are fixed in the task, one test each, in one brief. The contract is amended for the test count when they land.
  - MIN-4 (the 10 ms bound is asserted off its boundary) waits for the count-bound change: the time bound doesn't engage on MBP traffic while the count bound is 256 (the review's E2), and that change rewrites its tests.
  - MIN-5 (the fallback path's idle tick has no test) is filed in the `Dnnn` row with a trigger: production constructs a bare `NatsFeed` (`main.py:2565`) and never runs that path, and the gap is older than the range.
  - MIN-3, MIN-6 and MIN-7 ask for no change; they are in OPEN below.
- The follow-up test commit gets no review: need check, not needed. It adds two tests and no product code, so it doesn't reach the running system, and each test is pinned by a mutant that must fail it.
OPEN (none blocks the design):
1. F1 alone may not stop the overflow. In the dilated harness every batching consumer still dropped from a pinned queue at s=9. The cash session after the deploy decides (D-9). The review's MAJ-1 gives a mechanism: at 256 events per loop turn the consumer's rate is 256 times the loop's turn rate (its E2 on 3.11.15, synthetic work per turn: 20,321 events/s at 10 ms a turn, 5,089 at 50 ms, 1,278 at 200 ms, against 17, 3 and 1 before the fix).
2. Counter-evidence to the diagnosis: its M14 and M15 point figures are single runs of a harness that is bistable under dilation (one consumer spans 444 to 10,298 events/s at s=6 pinned, P18). The direction held on the runs here; the sizes are not established.
3. The per-trade and per-BBO suspension inside `EventBus.publish` stays (D-4). The live share of such events was not measured. It is a later lever, in its own plan. The review's E3 (MIN-3) sizes it: about two loop turns per published event, so 0.107 turns per event at a 5% share and 1.023 at 50%, against 6.000 before the fix. D-8's "at most 16 per 1,024" holds only for events whose body never suspends, and C3 proves the code is deployed, not the live turn cost.
4. Closed 2026-10-04T22:05Z by C7 (DONE, last entry): the running consumer took trades on all three products from the first minute of the session. The `main.py` call site still has no test of its own; C7 was its only guard (the review's MIN-7).
5. The system gets more active (fewer evicted events). The operator's go covers the deploy ("deploy if you need to").
6. Rollback was not rehearsed (caller's step 9).
7. No pass mark is set for the cash session: one session against one session has no concurrent control.
8. Closed: the full-suite baseline was measured before dispatch (DONE).
9. Tasks an MBP body spawns with `publish_sync` now start at the end of the batch, up to 255 events or 10 ms later, not after their own event (the review's MIN-6, analytic; `level_reaction.py:1111`). Their order is kept. A subscriber that reads the live `order_book` when it runs sees a book up to one batch newer than the event that fired it. Which subscribers read the book was not traced.
10. Closed 2026-10-04T10:12Z: the full suite on `main` at `1080219a` printed `9062 passed, 1 skipped, 26 deselected`, exit 0, after the operator freed memory (2,879 MB physical free at the start). The first run at `cc1f3e6c` had been stopped by the harness at 09:57Z, at about 92% with no failure printed, because the host had 1,082 MB of 16,075 MB free. `graphify update .` ran after it; the graph's `built_at_commit` is `1080219a`.
11. Found in the C7 logs, older than the open, and not this change (observed 2026-10-04T22:06Z; no frame of `stream_batched` or `idle_ticks` in any of them):
  - The monitor's database capacity gauges failed on all three products between 20:36Z and 21:13Z: six cycles on GC, four on ES, four on NQ. Each cycle is one `monitoring.db_pgdata_failed` with a `TimeoutError` on `SELECT pg_database_size(current_database())`, then nine `monitoring.db_hypertable_size_failed` and one `monitoring.db_metric_failed` with `PendingRollbackError`. The cascade after the first failure is D313's recorded mechanism (the loaders share one session and none rolls back); D313 gave the tape-freshness probe its own session, so `db.tape_stalled` was not blinded. What is new is the head of the cascade: a size query that timed out, where D313's was an invalidated connection. It healed itself; the logs hold no such line after 21:13:38Z. The market was shut, so no tape was at stake. The control: `feed`/`event_queue_depth` rows per ten minutes were 14 before the window, 10 to 12 from 20:50Z to 21:20Z, and 13 to 16 after, so the monitor's cycle slowed and never stopped.
  - Not established: the cause of the timeouts. The window coincides with the news fix's gates, run by this session in its worktree on D: (the apply run, the full Python suite, the frontend type check and test run, and the migration rehearsal; the commits that log them, `a9efc4b6` to `45d131c8`, are stamped 20:45Z to 21:18Z), and the Postgres volume is on D: too. That is a coincidence in time and no more: a later full Python suite on its own, 21:46Z to 21:50Z, raised none of these lines.
  - What it changes on Monday: no full suite, frontend test run, image build or throwaway database container on this host between 13:25Z and 20:00Z, so the cash-session reading of step 8 is not taken on a loaded host. Mine (D298). Trigger for a diagnosis: the same three events with the market open, or any `db_pgdata_failed` with no heavy run on the host.
  - A DNS failure at 19:36Z to 19:38Z (`[Errno -5] No address associated with hostname`: the CBOE chain fetch on ES, the Telegram poll on NQ), and one Telegram poll dropped by the server on all three products at 21:38:11Z. Both are single events inside libraries that retry.
12. The host was starved with the market open on 2026-10-05, from about 05:30Z to 06:22Z, and OPEN 11's diagnosis trigger fired (measured by this session, 06:13Z to 06:35Z). No event was dropped: `feed`/`queue_overflow_drops` read 0 on all three products from 05:30Z to 06:28Z.
  - The feed queue (`public.system_metrics`, `feed`/`event_queue_depth`; the bound is 50,000, `asyncio.Queue(maxsize=50_000)` in `feeds/nats_feed.py`). NQ read in the tens until 05:30Z. Its ten-minute maxima were then 5,160 (05:30Z), 3,098 (05:40Z), 873 (05:50Z), and 42,336 (06:00Z, the bucket of the peer's deploy). After the recreate NQ read 4,725 at its start, fell to 0, climbed again from 06:13Z to 3,982 at 06:18:16Z, and was 0 at 06:21:25Z. GC read 3,342 at its start, 1,846 at 06:20:39Z, and 5,262 at 06:21:31Z, then 0. ES read 3,262 at its start and about 0 after. NQ's monitor rows fell from 15 per ten minutes to 5 or 6, so the readings are sparse where the queue was deepest.
  - The host from 06:13Z to 06:21Z: CPU at 100% of 8 logical cores, 406 to 1,427 MB of physical memory free, 2,250 MB in Memory Compression. What ran in that hour: the peer's deploy (06:01:09Z to 06:09:41Z, by its report); a graph rebuild that a session's turn-end hook started at 06:00Z (`scripts/graphify_autoupdate.sh`), which ran 8 workers over 498 uncached files until 06:19:14Z and one process until about 06:25Z (the peer's reading of `graphify-out/.update.log`; `graph.json` is stamped 06:25:16Z); another session's volume-profile job, which ended at 06:21:09Z (that session's report); two headless browser runs, which ended at 06:16:00Z and 06:17:52Z (the peer's report); and this session's implementer leg for D628 from 06:13Z to 06:21Z. Which of these loaded the host from 05:30Z to 06:00Z was not established.
  - The trigger: the monitor's size gauges failed on all three products from 06:12:51Z to 06:18:13Z (`docker logs --since 45m` on each, read 06:34:35Z; oldest line 06:07:16Z). GC and ES logged 51 `monitoring.db_*` failure lines each and NQ 44. Each product logged four cycles headed by `monitoring.db_pgdata_failed`, between 06:13:56Z and 06:18:13Z and about 70 s apart. On GC and ES one earlier cycle, at 06:12:51Z and 06:12:53Z, was headed by `monitoring.db_hypertable_size_failed`, so the slow query is not only `pg_database_size`. No such line after 06:18:13Z.
  - The cause as far as it is measured. The engine sets asyncpg's `command_timeout` to 30 s (`PG_COMMAND_TIMEOUT_S` in `core/database.py`), so each head is a size query that ran past 30 s (mechanism). Timed by hand inside the database container, `select pg_database_size(current_database())` took 5,019 ms at 06:21:19Z (CPU 68%), 3,217 and 3,093 ms at 06:32:38Z (94%, as the frontend run ended), and 3,827 ms at 06:34:14Z (65%); the database is 17,339 MB. The host was never quiet in that hour, so there is no quiet figure, and no hand timing was taken inside the failing window. The control across products: ES's queue stayed near 0 and ES failed on the same cycles as GC and NQ, so a starved event loop in the product isn't the cause; the slow side is the database or the host under it. Not measured: whether CPU, memory, or disk made the query slow, and a lock wait inside the database.
  - A capped frontend run didn't repeat it. This session ran the whole `npx vitest run` for D628 at two workers from 06:27:09Z to 06:32:22Z with CPU at 97% to 100% and 548 to 785 MB free in the two readings taken during it. The queue maxima from 06:27Z to 06:34Z were 57 on GC, 311 on NQ, and 0 on ES, and no gauge failed.
  - Not fixed here, and one line for the record: the cascade behind each head (the loaders share one session and none rolls back, D313) turns one slow query into ten failed gauges for that cycle. It costs capacity readings only; the tape probe has its own session.
  - For the operator: the rule of OPEN 11 (no heavy run from 13:25Z to 20:00Z) can't be kept by one session, because the turn-end hook starts the graph rebuild from any session whose turn ends after a source file changed and `graph.json` is over 30 minutes old. By the script's own comment a rebuild with the extraction cached took 3 min 32 s (2026-08-11); the 8-worker phase is the extraction of uncached files, by the peer's reading of today's log. Neither was timed by this session.
```

## CONTRACT

**FROZEN:** 2026-10-04

**AMENDED:** D622 the code review found two properties that none of the eleven tests pinned (a stream that swallows a cancel, a timer armed for every event). A fourth commit adds one test for each, so deliverable 3 holds thirteen tests and C1 prints `13 passed`. Nothing else in the block changes.

Three commits, in this order: prefactor, red, green. One phase each.

**Deliverables**

1. `src/booksmart/feeds/idle_ticks.py` exists and holds `stream_with_idle_ticks(feed, *, idle_seconds=IDLE_TICK_SECONDS)` and `IDLE_TICK_SECONDS = 1.0`. `process_feed` in `src/booksmart/main.py` calls it, and the closure of the same name inside `process_feed` is gone.
2. `NatsFeed` has one new concrete method, `stream_batched(*, idle_seconds, clock=time.monotonic)`, which yields queued events in order with no Task and no timer per event, and `None` after an idle interval. `stream_with_idle_ticks` uses it when the feed has it, and keeps the pending-Task path for a feed that doesn't.
3. `tests/feeds/test_idle_ticks.py` holds the eleven tests in Steps and the two the code review added (a cancelled consumer ends as cancelled; 1,024 queued events arm at most 16 timers), and `tasks/queue-overflow-fix-2026-10-04/turns_probe.py` holds the probe in Steps.
4. A deploy by the dispatching session, and one cash session measured afterwards on all three products.

**Checks that decide done** (each is yes or no)

- C1. `PYTHONPATH=src python -m pytest tests/feeds/test_idle_ticks.py -q` prints `13 passed`.
- C2. At the red commit the same command prints `4 failed, 7 passed`, and the four are the ones named in step 2.
- C3. `PYTHONPATH=src python tasks/queue-overflow-fix-2026-10-04/turns_probe.py` prints `backlog 1024: turns=3` and `worst of 50 = 1`. Inside a deployed product container the same probe prints the same two figures on Python 3.11.
- C4. `git diff <base>..HEAD --stat -- src/booksmart/feeds/base.py services/ src/booksmart/heatmap src/booksmart/recorder src/booksmart/monitoring src/booksmart/core` prints nothing.
- C5. The caller's gates pass: `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check --no-cache src scripts tests`, `python scripts/vale_changed.py`.
- C6. Each of the twelve mutants in step 3 fails the test named beside it, and the tree is clean after the last revert.
- C7. After the deploy, at the first minute the market is open, each product's log shows the consumer running (the check is in "The caller's work").

**Anti-goals**

- No change to `BaseFeed` or `BaseOptionsFeed`, and no change to the signature or the body of any feed's `stream()`.
- No sampler change (F4a, F4b), no MBP coalescing (F2), no trade protection (F3), no recorder change (F4d), no monitoring change (F7), nothing under `services/rithmic-bridge`.
- No change to `EventBus.publish`, to any subscriber, or to the consumer body in `process_feed`.
- No new setting, environment variable, or config key. The two batch bounds are module constants.
- No shadow mode and no flag: the new path is the only path for `NatsFeed`.

## Premises

Every row was checked on 2026-10-04 against `0842a859`; the times in the last column are UTC and approximate to a few minutes. "Scratch" means the session scratchpad, which is not durable; the numbers are copied here and into Working notes.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | Today's consumer costs 6.000 event-loop turns per queued event on the container's Python 3.11.15, and an event arriving on a quiet feed reaches the consumer after 6 turns. | measured | Probe piped into `booksmart-booksmart-nq-1` (`python -B -`): `today: backlog n=1024 turns=6144 per_event=6.0000`, `n=5000 turns=30000`, `quiet feed ... max=6 min=5`. | 08:32Z |
| P2 | On the host's Python 3.12.10 the same consumer costs 3.000 turns per event and 3 turns on a quiet feed. The implementer's tests run here. | measured | Same probe on the host: `turns=3072 per_event=3.0000`, `quiet feed ... max=3 min=3`. | 08:32Z |
| P3 | The planned consumer costs 3 turns for 1,024 queued events, 19 for 5,000, and 1 turn on a quiet feed, on both Pythons. | measured | Same probe, the planned generator text: container and host both print `backlog n=1024 turns=3 per_event=0.0029`, `n=5000 turns=19`, `quiet feed ... max=1 min=1`. | 08:32Z |
| P4 | The closure `stream_with_idle_ticks` reads nothing from its enclosing scopes except `feed`, so moving it to a module with `feed` as a parameter changes no behaviour. | mechanism | `src/booksmart/main.py:6585-6604`. | 08:35Z |
| P5 | No test constructs `main()` or runs `process_feed`; the one test that names it reads the AST and checks only its first statement. | measured | Grep `process_feed\|stream_with_idle_ticks\|idle_tick` over `tests/`: 7 hits in 3 files, all comments or `tests/feeds/test_book_reseed_wiring.py:231-250` (the AST test). | 08:36Z |
| P6 | In production `feed` is a bare `NatsFeed`: no wrapper, no subclass. | mechanism | `src/booksmart/main.py:2565` (`feed = NatsFeed(nats_config, event_bus, order_book=order_book)`); grep `class \w+\((NatsFeed\|BaseFeed)\)` over `src/` returns only `NatsFeed`, `ReplayFeed`, `SyntheticFeed`. | 08:33Z |
| P7 | The consumer body can't raise into the stream: it's wholly inside `try/except Exception`. | mechanism | `src/booksmart/main.py:6668-6761`. | 08:00Z |
| P8 | When the stream ends, `process_feed` sleeps one second and opens a new stream; when the market gate closes it breaks out of the stream and abandons it. | mechanism | `src/booksmart/main.py:6655-6663`, `:6763`. | 08:36Z |
| P9 | `NatsFeed.stream()` ends when `_connected` is false, and `_on_disconnected` sets it false without emptying the queue, so "disconnected with events queued" is reachable. | mechanism | `src/booksmart/feeds/nats_feed.py:535`, `:1041`; `disconnect()` is the path that empties it, `:439-455`. | 08:00Z |
| P10 | A cancelled `asyncio.Queue.get()` loses no item: the item is taken by `get_nowait()` only after the wait returns. | mechanism | `inspect.getsource(asyncio.Queue.get)` printed from the NQ container (Python 3.11.15): the `while self.empty(): ... await getter ... except: ... raise` block, then `return self.get_nowait()`. | 08:32Z |
| P11 | `EventBus.publish` makes one Task per coroutine handler and awaits it, and the WebSocket server subscribes a coroutine handler to trades and quotes, so in production the consumer is suspended once per trade and per BBO event. | mechanism | `src/booksmart/core/event_bus.py:67-86`; `src/booksmart/websocket/server.py:110-112`, `:461-462`. | 08:00Z |
| P12 | Trades are consumed through a body line that logs `large_trade.pipeline_observability` at most once a minute, so that log line is a positive sign the consumer is running. | mechanism | `src/booksmart/main.py:6606-6653` (60 s throttle at `:6609`), called per trade at `:6689`. | 08:37Z |
| P13 | `feed_task` is never awaited and its watchdog loop ends when the task ends, so an exception that escapes `process_feed` stops the consumer with no log line of its own. | mechanism | `src/booksmart/main.py:6780-6781`, `:6872`; `src/booksmart/monitoring/consumer_stall.py:144`. | 08:37Z |
| P14 | The feed watchdog calls 10 s without a tick a stall, and the tick comes once per item the stream yields. | mechanism | `src/booksmart/monitoring/consumer_stall.py:30-32`; `src/booksmart/main.py:6667`. | 08:36Z |
| P15 | NQ's sampler period is 50 ms. | mechanism | `docker-compose.yml:224` (`HEATMAP_SAMPLE_INTERVAL_MS: "50"`). | 08:00Z |
| P16 | One MBP event's body cost 2.2 µs to 4.7 µs in the harness runs, so 256 of them hold the loop for about 0.6 ms to 1.2 ms. | observed | Held on the 7 scenario printouts read from the 08:25Z run: `per MBP event us: apply 1.47 \| heatmap throttled-return 0.28 \| level_reaction throttled-return 0.39` in the fast state, `3.29 \| 0.59 \| 0.78` in the slow one. | 08:25Z |
| P17 | In the diagnosis harness under a starved loop, the plan's design consumed more than today's consumer in the typical run of all three shapes, and not in every run of one of them. | observed | Events/s over every run today. `s`=9 pinned: today's 182 70 177 73 7, the design 555 819 956 803 1,934 1,907 (no overlap on the 5 and 6 measured). `s`=6 empty start, 1,500/s offered: today's 368 785 936 244 1,082, the design 1,246 1,490 1,494 1,473 1,493 296. `s`=6 pinned: today's 198 51 221 412 1,292 (median 221), the design's 14 runs 609 to 10,389 (median 2,687), with 4 of the 14 below today's best run. | 08:15Z to 08:30Z |
| P18 | The harness can't rank one batching consumer against another: one consumer's own repeats span 444 to 10,298 events/s at `s`=6 pinned. | observed | Held on the 8 shuffled repeats of the 08:30Z run, 4 consumers (rows in Working notes). | 08:30Z |
| P19 | From a pinned queue at `s`=9, every batching consumer still dropped events in most repeats. | observed | Held on the 4 repeats of the 08:25Z run: prototype drops/s 217 983 424 0; the plan's design 1,047 679 537 695. | 08:25Z |
| P20 | The planned test file gives `4 failed, 7 passed` before the green step and `11 passed` after it, and each of twelve mutants fails at least one test. | measured | Scratch run with the planned module text loaded in place of the real one (commands and the per-mutant result are in step 3). | 08:33Z |
| P21 | Each find text in Steps occurs exactly once in its file, and with every replacement applied `ruff check --no-cache` passes on `main.py`, `nats_feed.py` and `idle_ticks.py`, and the eleven tests pass against the exact planned `nats_feed.py` text. | measured | Scratch script applied the pairs to copies: five lines `occurrences of the find text = 1`; `ruff ... --stdin-filename <repo path>`: `All checks passed!` three times; `11 passed in 0.06s`. | 08:40Z |
| P22 | `ruff` reports I001 on the test file and on the probe only while `src/booksmart/feeds/idle_ticks.py` doesn't exist. | mechanism | `ruff check --diff --stdin-filename tests/feeds/test_idle_ticks.py`: the only change it wants is to move the `booksmart.feeds.idle_ticks` import into the third-party block, which is how it sorts a module it can't find. Step 1 creates the module before step 2 adds either file. | 08:38Z |
| P23 | Baselines: `tests/feeds` is `207 passed` (11.23 s); the six neighbour files in step 1 are `130 passed` (1.30 s). | measured | `PYTHONPATH=src python -m pytest tests/feeds -q` and the six-file command in step 1. | 08:03Z, 08:39Z |
| P24 | The image runs Python 3.11 and doesn't carry `tests/`. | mechanism | `Dockerfile`: `FROM python:3.11-slim`; `COPY` lines are `pyproject.toml`, `src/`, `alembic/`, `alembic.ini`, `skills/`, `config/`, `scripts/`. | 08:38Z |
| P25 | The cash session of 2026-10-02 (13:30Z to 20:00Z): `event_queue_depth` averaged ES 9,487.6, GC 9,810.5, NQ 13,953.4 and reached 50,000 on each; `queue_overflow_drops` rose by ES 2,237,873, GC 916,266, NQ 11,288,662. | measured | The query in "The caller's work", run for that window; 507 to 525 rows per product per metric. | 08:34Z |
| P26 | **Reason for not building it:** the call site in `main.py` gets no test of its own. A functional test would have to construct `main()`, which nothing in the suite does (P5), and a wrong call fails at the first open-market iteration, where check C7 reads it. | mechanism | P5 and P13 for the cost and the failure shape; the step 1 `git grep` check and C7 are what cover it. | 08:37Z |
| P27 | **Reason for not doing it:** `NatsFeed.stream()` keeps its body. It is the `BaseFeed` contract and tests call it directly. | measured | Grep `feed\.stream\(\)` over `tests/`: 27 hits in 7 files; in `src/`, `main.py:6587` and `options/engine.py:1371` (the options feed). | 08:36Z |
| P29 | Today's stream starts the Task for the next event before it yields the current one, so a stream abandoned between events can hold one event already taken from the queue. | mechanism | `src/booksmart/main.py:6599-6600`. | 08:36Z |
| P28 | **Reason for not doing it:** the suspension inside `publish` (P11) stays. Removing it reorders the WebSocket handler against the rest of a trade's body. How much of the live event stream it touches is not measured; see OPEN. | mechanism | `src/booksmart/core/event_bus.py:67-86`. | 08:00Z |

## Decisions

**D-1. The consumer reads the queue with direct awaits.** `NatsFeed.stream_batched` takes an event with `get_nowait()`; only when the queue is empty does it `await self._event_queue.get()` inside `asyncio.timeout(idle_seconds)`, and a timeout yields `None`. No Task and no timer per event. This is what takes the cost from 6.000 turns per event to 3 turns per 1,024 (P1, P3), and from 6 turns to 1 on a quiet feed.
- Rejected, the first design: keep the pending-`anext` Task for the first event of each wake and drain the rest through a sync `take_queued_event()`. It passes the backlog budget (9 turns per 1,024) but still pays the full Task path, 6 turns on Python 3.11, every time the queue runs empty, which on a healthy tape is most events. The harness can't separate the two (P18), so the turn counts decide.
- Rejected, the prototype as written (`harness2.py:205-219`): it has no idle tick, no time bound and no connection check, and it reads the feed's private queue from outside the feed.
- Rejected: returning a list of up to N events (they would sit outside the queue, so `disconnect()` couldn't clear them and `feed.event_queue_depth` would under-read), and hand-driving `anext()` with `send(None)` (a started coroutine can't be handed to a Task for the case where it suspends).
- **Write `asyncio.timeout`, never `asyncio.wait_for`.** The text in step 3 is the text measured on Python 3.11 (P3). `wait_for` behaves differently on 3.11 and 3.12 (P1 against P2 is that difference in today's code), and the host's tests can't see a 3.11-only cost.

**D-2. The new code is one concrete method on `NatsFeed`, reached by `getattr`.** `stream_with_idle_ticks(feed)` does `getattr(feed, "stream_batched", None)`; a feed that has it is iterated through it, and every other feed keeps the pending-Task path unchanged. `SyntheticFeed` and `ReplayFeed` are plain generators with no queue, so they have nothing to drain and still run through the same function and the same consumer loop.
- Rejected: `isinstance(feed, NatsFeed)` (the generic module would import `nats` and `msgpack`); reading `feed._event_queue` from `idle_ticks.py` (another object's private state); choosing the stream in `main.py` (two call shapes at a site no test reaches, P5); rewriting `NatsFeed.stream()` to delegate (P27, and the dispatch locked `stream()`).
- `stream_batched` takes `idle_seconds` as a required keyword, so `IDLE_TICK_SECONDS` in `idle_ticks.py` is the only place the one-second tick is written.

**D-3. A batch ends at 256 events or 10 ms, counted from the loop's last turn, and then the consumer yields with `await asyncio.sleep(0)`.**
- 256 is the only batch size with measurements behind it: every batch row of the diagnosis and every prototype run here used it. At 2.2 µs to 4.7 µs per MBP body (P16) a full batch holds the loop for about a millisecond on a healthy core, so on a healthy core the count is the bound that ends a batch.
- 10 ms is one fifth of the 50 ms sampler period (P15): the consumer can delay a sampler tick by at most a fifth of its period, plus one event's body. It binds when bodies are slow (a heatmap frame, a starved core).
- "From the loop's last turn" is a `loop.call_soon` marker set once per batch. A trade or a BBO event already suspends the consumer inside `publish` (P11); when that happens the loop has had its turn and the batch starts again. Rejected: counting the 10 ms from the batch's first event. On a slow loop a `publish` takes longer than 10 ms, so that variant yields again straight after every trade and BBO event, three turns where two were needed; the test `test_does_not_add_a_turn_for_a_consumer_that_yields_on_every_event` measures it (mutant M11). The harness doesn't separate the two variants (P18); the decision rests on the turn count.
- Rejected: a count bound alone (the dispatch locked count and time), and a setting for either bound (nobody asked for one).

**D-4. The suspension inside `event_bus.publish` is outside this change** (P11, P28). After this fix an MBP event costs the loop no turn, and a trade or a BBO event still costs the turns its `publish` takes. Taking that out means the WebSocket handler no longer runs before the rest of the event's body, which is a change to the emission path's ordering and needs its own plan. It is the next lever if the post-deploy session still overflows, and it is listed in OPEN.

**D-5. Edges.**
- *Cancellation and shutdown.* A cancel while the consumer waits on an empty queue raises `CancelledError` out of `queue.get()`, through both generators, and out of `process_feed`. Nothing was taken from the queue (P10). There is no pending Task to clean up on the `NatsFeed` path.
- *`_connected` goes false during a batch.* The `while self._connected` check runs before every take, so the stream ends before the next event and the rest stay queued, as with `stream()` today (P9). `process_feed` opens a new stream a second later (P8). Test: `test_stops_at_a_disconnect_and_leaves_the_rest_queued`, mutant M7.
- *Idle tick while events arrive.* Every yielded item ticks the watchdog (P14), so a busy stream needs no `None`. `None` comes only when the queue stayed empty for `idle_seconds`.
- *Body exception during a batch.* It can't reach the stream (P7); the next event is taken as usual.
- *The market gate closes.* `process_feed` breaks and abandons the stream (P8). Today the abandoned stream may hold one event its pending Task already took from the queue; the new path takes nothing ahead, so that event stays queued. This is the one behaviour difference outside the turn count, and it loses less.
- *A disconnect on a silent feed.* The stream yields one `None` at the idle timeout and then ends; today it ends without the `None`. The consumer does nothing with a `None` except tick the watchdog.

**D-6. What the consumer loop assumes, and that it still holds.** Per item: one `feed_watchdog.tick()`, one `market_data_allowed()` check, `continue` on `None`. Batching changes when the loop gets a turn, not what runs per item, so all three still run once per event. Order is the queue's order: one reader, `get_nowait()` and `get()` on the same `asyncio.Queue`.

**D-7. Tests assert through the stream's output and a loop-turn meter.** The meter is a task that is ready on every turn and counts its own wakeups. Events carry their sequence number in `bid_size`. Private state is used to arrange only (`_connected`, `_enqueue_event`, `_on_disconnected`). The idle tick is driven with `idle_seconds=0`, so no test sleeps. The replay test writes a temporary file, so it is marked medium.
- The test that pins the one-second idle tick (locked item 3) is `TestTheIdleTick::test_defaults_to_one_second`, with `test_a_silent_feed_yields_idle_ticks_and_then_the_late_event` for the tick itself.
- Rejected: an AST test that `process_feed` calls `stream_with_idle_ticks(feed)`. It would mirror one line of source. The site is covered by the step 1 `git grep` check, the review, and C7 (P26).

**D-8. The target, as a number.** Loop turns per consumed event when events are queued: 6.000 today in the container, at most 16 per 1,024 after (3 measured). Loop turns from an event's arrival to its delivery on a quiet feed: 6 today in the container, 1 after. The instruments are `test_of_1024_events_costs_the_loop_at_most_16_turns` and `test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn` on the host, and `turns_probe.py` in the container after the deploy (C3).

**D-9. The harness is not a gate.** It is bistable under dilation (P18), so no harness figure is a pass mark. Whether F1 alone stops the overflow is decided by the cash session after the deploy, read beside the 2026-10-02 baseline (P25) and the open probe.

**D-10. Review need check: needed.** The change reaches the live emission path on all three products, its call site has no test (P5), and a wrong call stops the consumer silently (P13). One `opus-code-reviewer` pass over the three commits before the deploy, scoped to `stream_with_idle_ticks`, `NatsFeed.stream_batched`, and the `process_feed` loop that calls them.

**D-11. No flag and no shadow stage** (ruling 2026-09-28). `NatsFeed` has one consumer path after the green commit.

**D-12. Record.** The caller allocates one `Dnnn` in `docs/work-inventory.md` with the green commit: the cause found (a Task and a timer per event), and the first design as a ruled-out option. Fewer evicted trades reach the signal path, so the system gets **more active**; the deploy is the operator's go in words.

## Steps

For the implementer. Work in the task's worktree. Every command is PowerShell and finishes well inside 30 seconds. Don't run the whole test suite; that is the caller's. Don't edit this plan file. Make the three commits in order and don't combine them. Copy the code blocks exactly; don't improve them.

Set this once per shell: `$env:PYTHONPATH = "src"`.

### Step 1 (prefactor). Move the idle-tick stream out of `main.py`

No test file is touched in this step.

**1a. Create `src/booksmart/feeds/idle_ticks.py`** with exactly this text:

```python
"""One-second idle ticks over a feed's event stream, without changing BaseFeed."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from .base import BaseFeed

# The consumer must wake at least this often on a silent tape: the feed watchdog
# and the market-hours gate both run once per item (consumer_stall.py).
IDLE_TICK_SECONDS = 1.0


async def stream_with_idle_ticks(
    feed: BaseFeed, *, idle_seconds: float = IDLE_TICK_SECONDS
) -> AsyncIterator[Any]:
    """Yield the feed's events in order, and None after each idle interval."""
    iterator = feed.stream().__aiter__()
    pending_event = asyncio.create_task(anext(iterator))
    try:
        while True:
            done, _ = await asyncio.wait({pending_event}, timeout=idle_seconds)
            if not done:
                yield None
                continue
            try:
                event = pending_event.result()
            except StopAsyncIteration:
                return
            pending_event = asyncio.create_task(anext(iterator))
            yield event
    finally:
        if not pending_event.done():
            pending_event.cancel()
            await asyncio.gather(pending_event, return_exceptions=True)
```

**1b. Edit `src/booksmart/main.py`, three places, all inside `process_feed`.** Find each by its text, not by a line number.

Edit A. Find (8 spaces of indent on both lines):

```python
        from .core.types import BBOEvent, OrderBookEvent, OrderBookSnapshot, TradeEvent

        large_trade_pipeline_stats = {
```

Replace with:

```python
        from .core.types import BBOEvent, OrderBookEvent, OrderBookSnapshot, TradeEvent
        from .feeds.idle_ticks import stream_with_idle_ticks

        large_trade_pipeline_stats = {
```

Edit B. Delete this whole block, and the one blank line after it, so that `last_large_trade_observability_log_at = datetime.now(timezone.utc)` is followed by one blank line and then `def log_large_trade_observability() -> None:`:

```python
        async def stream_with_idle_ticks():
            """Yield feed events plus one-second idle ticks without changing BaseFeed."""
            iterator = feed.stream().__aiter__()
            pending_event = asyncio.create_task(anext(iterator))
            try:
                while True:
                    done, _ = await asyncio.wait({pending_event}, timeout=1.0)
                    if not done:
                        yield None
                        continue
                    try:
                        event = pending_event.result()
                    except StopAsyncIteration:
                        return
                    pending_event = asyncio.create_task(anext(iterator))
                    yield event
            finally:
                if not pending_event.done():
                    pending_event.cancel()
                    await asyncio.gather(pending_event, return_exceptions=True)
```

Edit C. Find:

```python
            async for event in stream_with_idle_ticks():
```

Replace with:

```python
            async for event in stream_with_idle_ticks(feed):
```

Change nothing else in `main.py`. The comment under that line, which says the stream yields `None` every 1 s, stays as it is.

**1c. Verify.**

- `git grep -n "stream_with_idle_ticks" -- src/booksmart/main.py` prints exactly three lines: the import, the `async for event in stream_with_idle_ticks(feed):` line, and the comment line that starts ``# body — `stream_with_idle_ticks` yields None``. If it prints a line with `async def stream_with_idle_ticks`, edit B was not done.
- `python -m ruff check --no-cache src/booksmart/main.py src/booksmart/feeds/idle_ticks.py` prints `All checks passed!`.
- `python -m pytest tests/feeds/test_book_reseed_wiring.py tests/test_feed_consumer_watchdog.py tests/test_feed_discontinuity_reset.py tests/feeds/test_book_eviction_unseed.py tests/integration/test_nats_feed.py tests/integration/test_nats_feed_status.py -q` ends with `130 passed` (measured at `0842a859`, 1.30 s). `test_book_reseed_wiring.py` holds the AST test on `process_feed` and must stay green.
- `python -m pytest tests/feeds -q` ends with `207 passed` (P23).
- `git status --porcelain` shows exactly two paths: ` M src/booksmart/main.py` and `?? src/booksmart/feeds/idle_ticks.py` (plus the brief file, if it is in the worktree; don't add that).

**1d. Commit.**

```powershell
git add src/booksmart/main.py src/booksmart/feeds/idle_ticks.py
git commit -m "refactor(feed): move the idle-tick stream to a module" -m "The closure in process_feed becomes a function that takes the feed."
```

If a hook refuses the commit, read its message and fix what it names. Never pass `--no-verify`.

### Step 2 (red). Add the tests and the probe

No file under `src/` is touched in this step.

**2a. Create `tests/feeds/test_idle_ticks.py`** with exactly this text:

```python
"""The feed consumer's stream: order, idle ticks, and what a backlog costs the loop.

`stream_with_idle_ticks` sits between every feed and `process_feed`. These drive
real feeds through it and read only what it yields, and how many event-loop
turns pass while it yields them.
"""

from __future__ import annotations

import asyncio
import inspect
import json
from contextlib import aclosing
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.types import BBOEvent
from booksmart.feeds.idle_ticks import IDLE_TICK_SECONDS, stream_with_idle_ticks
from booksmart.feeds.simulator.replay_feed import ReplayFeed

try:
    import msgpack  # noqa: F401
    import nats  # noqa: F401

    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

    HAS_NATS = True
except ImportError:
    HAS_NATS = False

needs_nats = pytest.mark.skipif(not HAS_NATS, reason="nats-py / msgpack not installed")

_T0 = datetime(2026, 10, 2, 14, 30, tzinfo=timezone.utc)
_WAIT_S = 5


def _quote(number: int) -> BBOEvent:
    """A quote that carries its place in the sequence in `bid_size`."""
    return BBOEvent(
        instrument="NQZ6", timestamp=_T0, bid=21000.0, bid_size=number, ask=21000.25, ask_size=1
    )


def _backlogged_feed(count: int) -> NatsFeed:
    """A connected feed with `count` quotes already queued, numbered from 0."""
    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))
    feed._connected = True
    for number in range(count):
        feed._enqueue_event(_quote(number))
    return feed


class _LoopTurns:
    """Counts event-loop turns with a task that is ready on every one of them."""

    def __init__(self) -> None:
        self.count = 0
        self._task: asyncio.Task | None = None

    async def __aenter__(self) -> _LoopTurns:
        self._task = asyncio.create_task(self._spin())
        await asyncio.sleep(0)
        return self

    async def __aexit__(self, *exc_info) -> None:
        self._task.cancel()
        await asyncio.gather(self._task, return_exceptions=True)

    async def _spin(self) -> None:
        while True:
            self.count += 1
            await asyncio.sleep(0)


async def _next_item(stream):
    """The stream's next item, an event or an idle tick, or a failure after 5 s."""
    try:
        async with asyncio.timeout(_WAIT_S):
            return await anext(stream)
    except TimeoutError:
        pytest.fail(f"the stream yielded nothing for {_WAIT_S} s")


async def _take_events(stream, count: int, turns: _LoopTurns | None = None):
    """The next `count` events, idle ticks skipped, and the loop turn each arrived on."""
    events: list = []
    arrived_on: list[int] = []
    while len(events) < count:
        item = await _next_item(stream)
        if item is None:
            continue
        events.append(item)
        arrived_on.append(turns.count if turns is not None else 0)
    return events, arrived_on


async def _rest_of(stream, limit: int = 2000) -> list:
    """Every item until the stream ends; fails if it is still going after `limit`."""
    items: list = []
    try:
        async with asyncio.timeout(_WAIT_S):
            async for item in stream:
                items.append(item)
                if len(items) > limit:
                    pytest.fail(f"the stream had not ended after {limit} items")
    except TimeoutError:
        pytest.fail(f"the stream had not ended after {_WAIT_S} s and {len(items)} items")
    return items


def _longest_run_on_one_turn(arrived_on: list[int]) -> int:
    longest = run = 1
    for earlier, later in zip(arrived_on, arrived_on[1:], strict=False):
        run = run + 1 if earlier == later else 1
        longest = max(longest, run)
    return longest


def _one_ms_per_read():
    """A clock that moves 1 ms every time it is read."""
    now = [0.0]

    def clock() -> float:
        now[0] += 0.001
        return now[0]

    return clock


@needs_nats
class TestABacklog:
    async def test_arrives_whole_and_in_order(self):
        feed = _backlogged_feed(600)
        async with aclosing(stream_with_idle_ticks(feed)) as stream:
            events, _ = await _take_events(stream, 600)

        numbers = [event.bid_size for event in events]
        assert numbers == list(range(600)), (
            "600 queued quotes must reach the consumer once each and in queue order; "
            f"the first out of place is at position "
            f"{next(i for i, n in enumerate(numbers) if n != i)}"
        )

    async def test_of_1024_events_costs_the_loop_at_most_16_turns(self):
        feed = _backlogged_feed(1024)
        async with _LoopTurns() as turns, aclosing(stream_with_idle_ticks(feed)) as stream:
            before = turns.count
            events, _ = await _take_events(stream, 1024, turns)
            used = turns.count - before

        assert len(events) == 1024
        assert used <= 16, (
            f"consuming 1,024 already-queued events took {used} event-loop turns "
            f"({used / 1024:.3f} per event); the budget is 16 (0.016 per event), because "
            "a consumer that pays turns per event starves when the loop is slow"
        )

    async def test_never_runs_past_256_events_without_a_loop_turn(self):
        feed = _backlogged_feed(1024)
        async with _LoopTurns() as turns, aclosing(stream_with_idle_ticks(feed)) as stream:
            _, arrived_on = await _take_events(stream, 1024, turns)

        longest = _longest_run_on_one_turn(arrived_on)
        assert longest <= 256, (
            f"{longest} events reached the consumer without one event-loop turn between "
            "them; the bound is 256, so the NATS callbacks, the sampler and the recorder "
            "still run during a backlog"
        )

    async def test_hands_the_loop_back_once_a_batch_has_run_10_ms(self):
        feed = _backlogged_feed(1024)
        stream = feed.stream_batched(idle_seconds=IDLE_TICK_SECONDS, clock=_one_ms_per_read())
        async with _LoopTurns() as turns, aclosing(stream):
            _, arrived_on = await _take_events(stream, 1024, turns)

        longest = _longest_run_on_one_turn(arrived_on)
        assert longest <= 16, (
            f"with a clock that moves 1 ms per read, {longest} events reached the consumer "
            "without an event-loop turn; a batch must end once it has run 10 ms, so at "
            "most 16 here"
        )

    async def test_does_not_add_a_turn_for_a_consumer_that_yields_on_every_event(self):
        feed = _backlogged_feed(200)
        stream = feed.stream_batched(idle_seconds=IDLE_TICK_SECONDS, clock=_one_ms_per_read())
        async with _LoopTurns() as turns, aclosing(stream):
            before = turns.count
            for _ in range(200):
                await _next_item(stream)
                await asyncio.sleep(0)
            used = turns.count - before

        assert used <= 204, (
            f"a consumer that gave the loop a turn after each of 200 events was charged "
            f"{used - 200} more turns by the batch's 10 ms bound; the bound counts from the "
            "loop's last turn, so a trade's publish is not followed by a second yield"
        )

    async def test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn(self):
        feed = _backlogged_feed(0)
        received: list[int] = []

        async def consume() -> None:
            async with aclosing(stream_with_idle_ticks(feed)) as stream:
                async for item in stream:
                    if item is not None:
                        received.append(item.bid_size)

        consumer = asyncio.create_task(consume())
        for _ in range(10):
            await asyncio.sleep(0)
        turns_waited: list[int] = []
        for number in range(50):
            feed._enqueue_event(_quote(number))
            waited = 0
            while len(received) <= number and waited < 20:
                await asyncio.sleep(0)
                waited += 1
            turns_waited.append(waited)
        consumer.cancel()
        await asyncio.gather(consumer, return_exceptions=True)

        assert received == list(range(50))
        assert max(turns_waited) <= 1, (
            f"an event queued on a quiet feed reached the consumer after {max(turns_waited)} "
            "event-loop turns; the budget is 1, because a waiting consumer that needs a task "
            "per event pays several turns each on a slow loop"
        )

    async def test_stops_at_a_disconnect_and_leaves_the_rest_queued(self):
        feed = _backlogged_feed(600)
        async with aclosing(stream_with_idle_ticks(feed)) as stream:
            await _take_events(stream, 10)
            await feed._on_disconnected()
            rest = await _rest_of(stream)

        after = [item.bid_size for item in rest if item is not None]
        queued = feed.get_status()["event_queue_depth"]
        assert (after, queued) == ([], 590), (
            "a feed that lost its NATS connection ends the stream, as stream() does; "
            f"{len(after)} more events were yielded and {queued} of the 590 stayed queued"
        )


@needs_nats
class TestTheIdleTick:
    async def test_a_silent_feed_yields_idle_ticks_and_then_the_late_event(self):
        feed = _backlogged_feed(0)
        stream = stream_with_idle_ticks(feed, idle_seconds=0)
        async with _LoopTurns() as turns, aclosing(stream):
            before = turns.count
            first_two = [await _next_item(stream), await _next_item(stream)]
            used = turns.count - before
            feed._enqueue_event(_quote(7))
            late, _ = await _take_events(stream, 1)

        assert first_two == [None, None], (
            f"a feed with nothing queued must yield an idle tick per interval, got {first_two}"
        )
        assert used <= 20, (
            f"two idle ticks at an interval of 0 s took {used} event-loop turns; the stream "
            "is not using the interval it was given"
        )
        assert late[0].bid_size == 7, "the event that arrived after the idle ticks was lost"

    async def test_idle_ticks_resume_after_a_backlog_and_nothing_is_repeated(self):
        feed = _backlogged_feed(3)
        async with aclosing(stream_with_idle_ticks(feed, idle_seconds=0)) as stream:
            backlog, _ = await _take_events(stream, 3)
            after_backlog = await _next_item(stream)
            feed._enqueue_event(_quote(3))
            late, _ = await _take_events(stream, 1)

        assert after_backlog is None, (
            "once the backlog is consumed the next item must be an idle tick, got "
            f"quote {getattr(after_backlog, 'bid_size', after_backlog)}"
        )
        assert [e.bid_size for e in backlog + late] == [0, 1, 2, 3]

    def test_defaults_to_one_second(self):
        default = inspect.signature(stream_with_idle_ticks).parameters["idle_seconds"].default
        assert default == IDLE_TICK_SECONDS == 1.0, (
            f"the idle tick is {default} s; the feed watchdog calls 10 s without a tick a "
            "stall and the market-hours gate is checked once per item, so it stays at 1 s"
        )


@pytest.mark.medium
async def test_a_replay_feed_runs_through_the_same_stream(tmp_path):
    recording = tmp_path / "three_quotes.jsonl"
    recording.write_text(
        "".join(
            json.dumps(
                {
                    "type": "bbo",
                    "instrument": "GCZ6",
                    "timestamp": (_T0 + timedelta(seconds=number)).isoformat(),
                    "bid": 3299.9,
                    "bid_size": number,
                    "ask": 3300.1,
                    "ask_size": 5,
                }
            )
            + "\n"
            for number in range(3)
        ),
        encoding="utf-8",
    )
    feed = ReplayFeed(str(recording), speed=0, loop=False)
    await feed.connect()

    async with aclosing(stream_with_idle_ticks(feed)) as stream:
        items = await _rest_of(stream)

    assert [getattr(item, "bid_size", item) for item in items] == [0, 1, 2], (
        "a feed with no queue to drain must still yield its events in order and end "
        "when the recording does"
    )
```

**2b. Create `tasks/queue-overflow-fix-2026-10-04/turns_probe.py`** (a new directory beside this plan) with exactly this text:

```python
"""Count event-loop turns the feed consumer's stream costs. In memory; reads and writes nothing.

Host:      PYTHONPATH=src python tasks/queue-overflow-fix-2026-10-04/turns_probe.py
Container: pipe this file to `python -B -` inside a product container (PowerShell, via cmd /c).
"""

import asyncio
import sys

from booksmart.feeds.idle_ticks import stream_with_idle_ticks
from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig


def _feed(queued: int) -> NatsFeed:
    feed = NatsFeed(config=NatsFeedConfig(url="nats://probe:4222"))
    feed._connected = True
    for number in range(queued):
        feed._event_queue.put_nowait(number)
    return feed


async def _backlog_turns(queued: int) -> tuple[int, bool]:
    feed = _feed(queued)
    turns = 0

    async def spin() -> None:
        nonlocal turns
        while True:
            turns += 1
            await asyncio.sleep(0)

    spinner = asyncio.create_task(spin())
    await asyncio.sleep(0)
    start = turns
    got = []
    stream = stream_with_idle_ticks(feed)
    async for item in stream:
        if item is not None:
            got.append(item)
        if len(got) == queued:
            break
    used = turns - start
    await stream.aclose()
    spinner.cancel()
    return used, got == list(range(queued))


async def _quiet_feed_turns(events: int = 50) -> int:
    feed = _feed(0)
    got = []

    async def consume() -> None:
        async for item in stream_with_idle_ticks(feed):
            if item is not None:
                got.append(item)

    consumer = asyncio.create_task(consume())
    for _ in range(10):
        await asyncio.sleep(0)
    worst = 0
    for number in range(events):
        feed._event_queue.put_nowait(number)
        waited = 0
        while len(got) <= number and waited < 50:
            await asyncio.sleep(0)
            waited += 1
        worst = max(worst, waited)
    consumer.cancel()
    await asyncio.gather(consumer, return_exceptions=True)
    return worst


async def main() -> None:
    print("python", sys.version.split()[0])
    for queued in (1024, 5000):
        used, in_order = await _backlog_turns(queued)
        print(f"backlog {queued}: turns={used} per_event={used / queued:.4f} in_order={in_order}")
    print(f"quiet feed: turns from arrival to delivery, worst of 50 = {await _quiet_feed_turns()}")


asyncio.run(main())
```

**2c. Verify that the tests fail for the stated reason.**

- `python -m pytest tests/feeds/test_idle_ticks.py -q` ends with `4 failed, 7 passed`. The four, and why each fails:

  | test (all in `TestABacklog`) | fails with |
  |---|---|
  | `test_of_1024_events_costs_the_loop_at_most_16_turns` | `AssertionError: consuming 1,024 already-queued events took 3072 event-loop turns (3.000 per event); the budget is 16` |
  | `test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn` | `AssertionError: an event queued on a quiet feed reached the consumer after 3 event-loop turns; the budget is 1` |
  | `test_hands_the_loop_back_once_a_batch_has_run_10_ms` | `AttributeError: 'NatsFeed' object has no attribute 'stream_batched'` |
  | `test_does_not_add_a_turn_for_a_consumer_that_yields_on_every_event` | `AttributeError: 'NatsFeed' object has no attribute 'stream_batched'` |

  The first two are the red tests for the defect: the assertion that must fail is the turn budget. The other two fail because the method they test doesn't exist yet. If any other test fails, or if the count is not `4 failed, 7 passed`, stop and report; don't change a test to make it pass or fail.
- `python tasks/queue-overflow-fix-2026-10-04/turns_probe.py` prints `backlog 1024: turns=3072 per_event=3.0000 in_order=True`, `backlog 5000: turns=15000 per_event=3.0000 in_order=True` and `quiet feed: turns from arrival to delivery, worst of 50 = 3`.
- `python -m ruff check --no-cache tests/feeds/test_idle_ticks.py tasks/queue-overflow-fix-2026-10-04/turns_probe.py` prints `All checks passed!`. If it reports I001 (import order), step 1's module is missing; go back to step 1 (P22).

**2d. Commit.**

```powershell
git add tests/feeds/test_idle_ticks.py tasks/queue-overflow-fix-2026-10-04/turns_probe.py
git commit -m "test(feed): pin the consumer stream's turn cost" -m "Four tests fail until the batched NatsFeed stream exists."
```

### Step 3 (green). Hand queued events over in batches

No test file is touched in this step. **This step is on the live emission path** (see Risks): copy the text exactly.

**3a. Edit `src/booksmart/feeds/nats_feed.py`, two places.** The file already imports `asyncio`, `time`, `AsyncIterator` and `Callable`; add no import.

Edit A. Find (near the top of the file):

```python
logger = logging.getLogger(__name__)


# ── Front-month query exceptions
```

The last line continues with a run of `─` characters; leave them. Insert five lines so that the text reads:

```python
logger = logging.getLogger(__name__)

# A backlog is handed over in batches so the NATS callbacks, the sampler and the
# recorder still run: 256 is the batch the diagnosis measured, 10 ms a fifth of the
# 50 ms sampler period (tasks/queue-overflow-fix-2026-10-04.md).
_MAX_BATCH_EVENTS = 256
_MAX_BATCH_SECONDS = 0.010


# ── Front-month query exceptions
```

Edit B. In `class NatsFeed`, find the end of `stream()` and the start of `is_connected()`:

```python
            except asyncio.CancelledError:
                break

    def is_connected(self) -> bool:
```

Insert the new method between them, so that the text reads:

```python
            except asyncio.CancelledError:
                break

    async def stream_batched(
        self, *, idle_seconds: float, clock: Callable[[], float] = time.monotonic
    ) -> AsyncIterator[TradeEvent | OrderBookEvent | BBOEvent | OrderBookSnapshot | None]:
        """Queued events in order with no task or timer each, and None after an idle interval.

        Ends when the connection drops, as stream() does. The consumer holds the loop
        for at most one batch, counted from the loop's last turn.
        """
        loop = asyncio.get_running_loop()
        loop_turned = True

        def mark_loop_turn() -> None:
            nonlocal loop_turned
            loop_turned = True

        taken = 0
        batch_started = 0.0
        while self._connected:
            if loop_turned:
                loop_turned = False
                loop.call_soon(mark_loop_turn)
                taken = 0
                batch_started = clock()
            elif taken >= _MAX_BATCH_EVENTS or clock() - batch_started >= _MAX_BATCH_SECONDS:
                await asyncio.sleep(0)
                continue
            try:
                event = self._event_queue.get_nowait()
            except asyncio.QueueEmpty:
                try:
                    async with asyncio.timeout(idle_seconds):
                        event = await self._event_queue.get()
                except TimeoutError:
                    event = None
            yield event
            taken += 1

    def is_connected(self) -> bool:
```

Don't change `stream()`. Don't replace `asyncio.timeout` with `asyncio.wait_for` (D-1). Don't add a `try/except asyncio.CancelledError`.

**3b. Edit `src/booksmart/feeds/idle_ticks.py`, two places.**

Edit A. Find:

```python
from collections.abc import AsyncIterator
from typing import Any
```

Replace with:

```python
from collections.abc import AsyncIterator
from contextlib import aclosing
from typing import Any
```

Edit B. Find:

```python
    """Yield the feed's events in order, and None after each idle interval."""
    iterator = feed.stream().__aiter__()
```

Replace with:

```python
    """Yield the feed's events in order, and None after each idle interval."""
    batched = getattr(feed, "stream_batched", None)
    if batched is not None:
        async with aclosing(batched(idle_seconds=idle_seconds)) as items:
            async for item in items:
                yield item
        return
    iterator = feed.stream().__aiter__()
```

Change nothing in `main.py` in this step.

**3c. Verify.**

- `python -m pytest tests/feeds/test_idle_ticks.py -q` ends with `11 passed`.
- `python tasks/queue-overflow-fix-2026-10-04/turns_probe.py` prints `backlog 1024: turns=3 per_event=0.0029 in_order=True`, `backlog 5000: turns=19 per_event=0.0038 in_order=True` and `quiet feed: turns from arrival to delivery, worst of 50 = 1`.
- `python -m pytest tests/feeds -q` ends with `218 passed` (207 before, plus these eleven).
- The six-file command from step 1c ends with `130 passed`.
- `python -m ruff check --no-cache src/booksmart/feeds src/booksmart/main.py tests/feeds/test_idle_ticks.py` prints `All checks passed!`.

**3d. Commit.**

```powershell
git add src/booksmart/feeds/nats_feed.py src/booksmart/feeds/idle_ticks.py
git commit -m "fix(feed): hand queued events over in batches" -m "The consumer paid a task and a timer per event, six loop turns each." -m "Queued events now cost no turn; a batch ends at 256 events or 10 ms."
```

**3e. Mutation check, after the commit.** Do this only once step 3d's commit exists, because the revert below restores the committed text. For each row: make the one edit, run `python -m pytest tests/feeds/test_idle_ticks.py -q`, check that the named test is among the failures, then run the revert and go to the next row. Report the last line of each run. "nats" is `src/booksmart/feeds/nats_feed.py` and "idle" is `src/booksmart/feeds/idle_ticks.py`. Every nats edit is inside `stream_batched`; `stream()` and the other methods have similar lines, so don't touch those.

Revert, after every row: `git checkout -- src/booksmart/feeds/nats_feed.py src/booksmart/feeds/idle_ticks.py`

| # | guard | file | the edit (the mutant) | test that must fail | run time |
|---|---|---|---|---|---|
| M1 | the loop gets a turn between batches | nats | replace the line `await asyncio.sleep(0)` with `loop_turned = True` | `test_never_runs_past_256_events_without_a_loop_turn` and `test_hands_the_loop_back_once_a_batch_has_run_10_ms` | under 1 s |
| M2 | the count bound | nats | `_MAX_BATCH_EVENTS = 256` becomes `_MAX_BATCH_EVENTS = 100_000` | `test_never_runs_past_256_events_without_a_loop_turn` | under 1 s |
| M3 | the time bound exists | nats | delete ` or clock() - batch_started >= _MAX_BATCH_SECONDS` from the `elif` line | `test_hands_the_loop_back_once_a_batch_has_run_10_ms` | under 1 s |
| M4 | queue order | nats | `event = self._event_queue.get_nowait()` becomes `event = self._event_queue.get_nowait() if taken else self._event_queue._queue.pop()` | `test_arrives_whole_and_in_order` (three more fail with it) | under 1 s |
| M5 | `NatsFeed` takes the batched path | idle | `batched = getattr(feed, "stream_batched", None)` becomes `batched = None` | `test_of_1024_events_costs_the_loop_at_most_16_turns` and `test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn` | under 1 s |
| M6 | the idle tick | nats | the line `event = None` becomes `continue` | `test_a_silent_feed_yields_idle_ticks_and_then_the_late_event` and `test_idle_ticks_resume_after_a_backlog_and_nothing_is_repeated` | about 10 s |
| M7 | the stream ends at a disconnect | nats | in `stream_batched` only, `while self._connected:` becomes `while True:` | `test_stops_at_a_disconnect_and_leaves_the_rest_queued` | about 5 s |
| M8 | a feed with no queue still works | idle | `batched = getattr(feed, "stream_batched", None)` becomes `batched = feed.stream_batched` | `test_a_replay_feed_runs_through_the_same_stream` | under 1 s |
| M9 | the tick is one second | idle | `IDLE_TICK_SECONDS = 1.0` becomes `IDLE_TICK_SECONDS = 20.0` | `test_defaults_to_one_second` | under 1 s |
| M10 | the time bound is 10 ms | nats | `_MAX_BATCH_SECONDS = 0.010` becomes `_MAX_BATCH_SECONDS = 0.100` | `test_hands_the_loop_back_once_a_batch_has_run_10_ms` | under 1 s |
| M11 | the window counts from the loop's last turn | nats | delete the line `loop.call_soon(mark_loop_turn)`, and add the line `loop_turned = True` directly under `await asyncio.sleep(0)` at the same indent | `test_does_not_add_a_turn_for_a_consumer_that_yields_on_every_event` | under 1 s |
| M12 | the stream uses the interval it is given | idle | `batched(idle_seconds=idle_seconds)` becomes `batched(idle_seconds=1.0)` | `test_a_silent_feed_yields_idle_ticks_and_then_the_late_event` | about 3 s |

Each mutant is at the seam the consumer reads (what the stream yields and when the loop turns), not at a line a test names. A mutant that does NOT fail its test is a finding: stop and report it, don't adjust the test.

After the last revert: `(git status --porcelain -- src tests | Measure-Object).Count` prints `0` (a count, because an empty answer from a dead shell would also look clean), and `git log --oneline -3` shows the three commits of steps 1 to 3. Then run `python -m pytest tests/feeds/test_idle_ticks.py -q` once more; it ends with `11 passed`.

**Stop and report, without working around it, if:** a find text occurs zero times or more than once; any count above differs (`130 passed`, `207 passed`, `4 failed, 7 passed`, `11 passed`, `218 passed`); a test other than the four named ones fails at step 2; a mutant survives; or anything seems to need an edit to `src/booksmart/feeds/base.py`, to any `stream()` method, or to a file this plan doesn't name.

## The caller's work

For the dispatching session. None of this is the implementer's, and none of it starts before the operator's go in words (the plan ends the work).

1. **Before dispatch.** Date the `**FROZEN:**` line. Create the worktree from `main`, copy the brief in as an untracked file, and check `PYTHONPATH=src python -m pytest tests/feeds -q` prints `207 passed` there (the baseline of P-rows measured at `0842a859`; if `main` has moved under `src/booksmart/feeds` or `tests/feeds`, re-measure the three baselines first). Measure the full-suite baseline once; this plan did not (OPEN 8).
2. **After the three commits.** `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check --no-cache src scripts tests`, `python scripts/vale_changed.py`. Then C4 as a count: `(git diff <base>..HEAD --stat -- src/booksmart/feeds/base.py services/ src/booksmart/heatmap src/booksmart/recorder src/booksmart/monitoring src/booksmart/core | Measure-Object).Count` prints `0`. Then re-run the twelve mutants yourself or read the implementer's twelve last lines against the table in 3e (C6); this is the full `pin-the-defect` routine, because the tests guard the emission path.
3. **Review.** One `opus-code-reviewer` pass over the three commits, scoped per D-10. Write its report to a tracked file before the next action. Findings go to the implementer as one fix brief.
4. **Record.** Allocate the `Dnnn` in `docs/work-inventory.md` (D-12) and commit it path-scoped. Update this file's status block at each commit and each dispatch, with shas in DONE.
5. **Deploy.** `scripts/deploy.ps1`, on the operator's go in words, with the market closed where possible (it reopens 2026-10-04T22:00Z) and before 2026-10-05T13:25Z, when `tasks/queue-overflow-diagnosis-2026-10-04/open-probe.ps1` runs. First the staged-environment check from `AGENTS.md` (names only; the cheap discriminator is `.env.prod`'s `LastWriteTimeUtc` against each container's `Created`), and the derived list of what the image would ship, so the deploy carries this fix and nothing unexamined.
6. **C3 in the container, straight after the deploy.** `tasks/` is not in the image, so pipe the probe in: `cmd /c "docker exec -i booksmart-booksmart-nq-1 python -B - < tasks\queue-overflow-fix-2026-10-04\turns_probe.py"`. It must print `python 3.11`, `backlog 1024: turns=3` and `worst of 50 = 1`. This form was used for the measurements in P1 and P3. It proves the deployed code, on 3.11, and does not touch the live feed (the probe builds its own `NatsFeed` in memory and never connects).
7. **C7, the consumer is running.** A closed-market deploy does not exercise the new path: the market gate keeps `process_feed` out of the stream until 22:00Z. So at 22:01Z to 22:05Z, for each of `booksmart-booksmart-1` (GC), `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`: `cmd /c "docker logs --tail 400 <container> > <file> 2>&1"`, then read the file. Pass: the newest line's own UTC stamp is within a minute of now, and there is at least one `large_trade.pipeline_observability` line stamped after 22:00Z (healthy is about one a minute while trades flow, P13). Fail, or any traceback naming `stream_batched` or `idle_ticks`: roll back at once (step 9). Also confirm `feed`/`event_queue_depth` rows are still arriving with the query in step 8 over the last ten minutes.
8. **The cash session, 2026-10-05 13:30Z to 20:00Z, all three products.** After 20:00Z run the P25 query with those bounds:
   `select instrument, metric_name, count(*) n, round(avg(value)::numeric,1) avg, max(value) max, max(value)-min(value) rise from public.system_metrics where component='feed' and metric_name in ('event_queue_depth','queue_overflow_drops') and time >= '2026-10-05 13:30+00' and time < '2026-10-05 20:00+00' group by 1,2 order by 2,1;`
   Read it beside the 2026-10-02 baseline (P25: depth avg ES 9,487.6, GC 9,810.5, NQ 13,953.4, max 50,000 on each; drops rise ES 2,237,873, GC 916,266, NQ 11,288,662) and beside the open probe's output. `rise` is wrong across a process restart (the counter resets), so check each container's `StartedAt` is before 13:30Z. No pass mark is set here: one session against one session is a before-and-after with no concurrent control, so report the three pairs and the probe, and let the operator read them. If any product still pins at 50,000, the next lever is D-4, in its own plan.
9. **Rollback.** Not rehearsed by this plan (OPEN 6). The fix is three commits touching two source files and no schema, config or environment, so `git revert` of the green commit alone restores today's consumer (the prefactor is behaviour-preserving and can stay), followed by a deploy. Confirm before the deploy whether `scripts/deploy.ps1` keeps a previous image to return to faster.

## Risks and escalation

**High-risk surface: yes.** Steps 1 and 3 change the live feed consumer, which every trade, BBO and book event on all three products passes through on its way to the signal and emission path. Hence the literal steps, the twelve mutants, and the review in D-10.

- **A wrong call is silent.** `feed_task` is never awaited, so an exception that escapes `process_feed` stops the consumer and nothing crashes (P13). The `main.py` call site has no test (P5, D-7). What covers it: the step 1 `git grep` (three lines), the review, and C7.
- **The new path first runs at market open**, not at deploy, if the deploy is made with the market closed. C7 exists for that; somebody must be at the log at 22:00Z.
- **The system gets more active.** Fewer evicted events means more trades reach the detectors. This is the intent of the fix, and it is why the deploy needs the operator's go in words.
- **F1 alone may not stop the overflow.** In the dilated harness every batching consumer still dropped from a pinned queue at `s`=9 (P17, P18). The cash session decides (D-9).
- **Python version.** The host runs 3.12 and the image 3.11. `asyncio.timeout` exists on both and was measured on both (P1 to P3). The implementer must not replace it with `asyncio.wait_for`; the host's tests would stay green and the container would pay a Task per empty-queue wait.
- **The implementer "improves" the block.** The method's shape (the `call_soon` marker, the `elif`, the `continue`) is what the mutants pin. A rewrite that passes the eleven tests but not the twelve mutants is a failure of step 3e, and a rewrite of `stream()` breaks an anti-goal.
- **The 30 s cap.** The slowest command here is mutant M6 at about 11 s; `tests/feeds` takes about 11 s. Nothing in Steps is near the cap on this host; a much slower run is a finding, not something to retry.

**Hard stops** (hand back, don't proceed): a test already failing before step 1; any need to touch `BaseFeed`, `BaseOptionsFeed` or a `stream()` signature; a surviving mutant; a count that differs from the plan's; a fourth phase appearing (that goes to the xhigh tier).

## Working notes

- Plan written against `0842a8590462dd643e862a7ceab0324d12a7dc74`; `src/` last changed at `7f536b80`.
- `stream_with_idle_ticks` is a closure inside `process_feed` inside `main()` (`src/booksmart/main.py:6585-6604`), closing over `feed` only. Nothing under `tests/` references it (grep for `stream_with_idle_ticks|idle_tick` over `tests/`, `src/`, `scripts/`: hits only in `main.py` and a comment at `src/booksmart/monitoring/consumer_stall.py:30`). So no test pins the idle tick today, and the function can't be imported by a test. A prefactor has to move it to a module first.
- The only consumer is `async for event in stream_with_idle_ticks():` at `main.py:6663`. Per item it runs `feed_watchdog.tick()`, then `market_data_allowed()` (break when closed), then `continue` on `None`. The whole body is inside `try/except Exception` (`main.py:6668-6761`), so a body exception never reaches the generator.
- `NatsFeed.stream` is `main`'s `nats_feed.py:531-542`: `while self._connected:` / `wait_for(self._event_queue.get(), timeout=1.0)` / `yield`. `disconnect()` sets `_connected = False` and then empties the queue (`nats_feed.py:439-455`).
- `EventBus.publish` creates one Task per coroutine handler and awaits each (`src/booksmart/core/event_bus.py:67-86`); with no coroutine handler it never suspends.
- The harness prototype `batch_source` (`tasks/queue-overflow-diagnosis-2026-10-04/harness2.py:205-219`) reads `feed._event_queue` directly, has no idle tick, no time bound and no `_connected` check, with `max_batch=256` and `await asyncio.sleep(0)` between batches. Every "batch" row of M7, M14, and M15 ran at 256.
- `SyntheticFeed.stream` and `ReplayFeed.stream` are plain async generators with no queue (`feeds/simulator/synthetic_feed.py:108`, `replay_feed.py:84`), so they have nothing to drain and stay on the pending-Task path.
- Ruled out: driving `anext()` by hand with `send(None)` to learn whether it would suspend (one path for every feed, no Task). A coroutine that has already been started can't be handed to a Task afterwards, so the suspended case has no clean continuation.
- 08:00Z, measured (in-memory probe, real `NatsFeed`, empty body): loop turns to consume N queued events. Host Python 3.12.10: today 3.000 per event, planned design 6 turns for 1,024. NQ container Python 3.11.15: today 6.000 per event (M6 reproduced), planned 9 turns for 1,024 and 25 for 5,000. The host figure differs from M6 because `asyncio.wait_for` makes no Task on 3.12. The implementer's tests run on the host, so the red test fails at 3,072 turns there, not 6,144.
- 08:05Z, measured in the scratchpad: the planned test file against the prefactor stage gives `2 failed, 7 passed`; against the green stage `9 passed`; ten mutants of the green stage are each killed (table in the plan, not yet written at this note).
- 08:07Z, prediction written BEFORE the run: the planned consumer in the diagnosis harness under a dilated loop (`s` = 6, 9, 14, pinned start; `s` = 6 empty start; 1,000 ms sampler at `s` = 9), beside the measured prototype in the same run. Predicted: within the harness's own factor of 1.6 of the prototype in every shape, and somewhat below it at `s` = 9 and 14 because the 10 ms bound adds loop turns. Result follows in the next note.
- 08:09Z, result: **the prediction FAILED, and the first design is withdrawn.** Same run, prototype against the first design ("drain after the pending-Task path, 10 ms wall bound from batch start"), consumed/s: `s`=6 pinned 10,852 against 10,863; `s`=9 pinned 593 against **178**; `s`=14 pinned 156 against 130; `s`=9 with the 1,000 ms sampler 11,475 (0 drops) against **8,530** (15 drops); `s`=6 EMPTY start 1,127 against **457** (queue 1,853 against 5,214 at the end); idle core 11,497 against 11,498. Two causes, both read off the code. (a) When the queue runs empty the first design goes back to the pending-Task path, six loop turns on Python 3.11 before the next event, and on a saturated loop every turn carries a round of fixed work; the prototype's `await q.get()` costs one turn. (b) The 10 ms bound was measured from the batch start on the wall clock, so after a trade's `await event_bus.publish` (two turns, 50 to 130 ms each when saturated) it always tripped and added a third turn. The bound has to count time since the loop last had a turn.
- The first design, for the record, so it is not proposed again: `stream_with_idle_ticks` kept its pending `anext` Task and `asyncio.wait` for the first event of each wake, then drained `NatsFeed.take_queued_event()` (a sync `get_nowait` wrapper) with `sleep(0)` every 256 events or 10 ms of wall time. It passed every deterministic test and all ten mutants, and lost to the prototype under a starved loop.
- 08:15Z and 08:18Z, two more single runs with a second design ("direct awaits": `get_nowait`, else `await queue.get()` under `asyncio.timeout`, no Task; the time window restarts whenever the loop has had a turn). **They show the harness is bistable near `s`=6, so the 08:09Z note's causes (a) and (b) are hypotheses, not findings, and no single run ranks two consumers.** The same code in consecutive runs: second design, `s`=6 pinned, 10,193/s then 749/s; `s`=6 empty start, 1,493/s then 296/s. The prototype, `s`=6 pinned, over four runs today and the diagnosis: 2,018, 10,852, 9,645, 11,467; `s`=9 pinned: 970, 593, 453, 1,125. In the slow state the loop does about 50 turns a second and each trade costs two turns (its `publish`), so the batch ends at every trade (1 in 32 of the pinned queue). Today's consumer in the same two runs: `s`=6 pinned 1,292/s, `s`=9 pinned 7/s, `s`=6 empty 1,082/s.
- 08:20Z, dispatched to the NQ container: a replicated run, five consumers (today's, the prototype, the first design, the second design, and the second design without the loop-turn marker) by three shapes (`s`=6 pinned, `s`=6 empty, `s`=9 pinned) by four repeats, order rotated per repeat. Output: scratchpad `f1\out-rep.txt` (not durable; the table goes here when it lands).
- 08:25Z, the replicated run (consumed/s per repeat; "first design" is the 08:09Z one, "no marker" is the second design with its window counted from the batch start):

  | shape | today's | prototype | first design | second, no marker | second design |
  |---|---|---|---|---|---|
  | `s`=6 pinned | 198 51 221 412 | 9,874 11,104 6,536 10,221 | 8,088 10,504 7,800 10,220 | 6,857 6,800 4,995 1,952 | 8,212 2,048 757 609 |
  | `s`=6 empty start | 368 785 936 244 | 226 1,041 310 369 | 810 1,467 1,243 1,002 | 1,493 1,096 1,467 1,492 | 1,246 1,490 1,494 1,473 |
  | `s`=9 pinned | 182 70 177 73 | 1,785 513 1,079 1,507 | 172 313 201 201 | 506 214 1,071 1,725 | 555 819 956 803 |

  In that run each consumer always followed the same neighbour, so 08:30Z repeated `s`=6 pinned eight times with the order shuffled per repeat (seed 20261004): prototype 1,150 3,594 718 7,314 3,884 6,490 9,431 10,995; first design 444 10,204 8,383 5,193 9,459 9,806 10,247 10,298; no marker 11,163 10,424 2,736 6,659 5,676 10,165 4,859 1,306; second design 10,389 8,829 8,969 811 6,923 2,188 2,477 2,896.
- **What the harness can and can't say.** Held on the runs above: every batching consumer beat today's at `s`=6 pinned and `s`=9 pinned in every repeat's median, and all of them still overflow from a pinned queue at `s`=9. It can't rank the batching consumers against each other: one consumer's own repeats span a factor of 25 at `s`=6 pinned (444 to 10,298). Both states have the loop 100% occupied with the same 0.84 s of work in 5 s; in the slow one the same code runs at half speed per call (MBP apply 3.1 µs against 1.5 µs, sampler tick 4.7 ms against 3.7 ms), which reads as a cold cache after each long sleep, a property of sleep-based dilation. Not tested further. **So the design is chosen on the deterministic turn counts, and the diagnosis's single-run M14 and M15 figures are one draw each from this spread.**
- 08:33Z, the second design is the plan's design. Scratch run of the planned test file (11 tests): against the prefactor stage `4 failed, 7 passed` (1,024 queued events took 3,072 turns; a quiet-feed event arrived after 3 turns; two tests fail on the missing `NatsFeed.stream_batched`); against the green stage `11 passed`; twelve mutants each killed (table in Steps, not yet written at this note).
- Ruled out: returning a list of up to N events from the feed. The events would sit outside the queue, so `disconnect()` could not clear them and `feed.event_queue_depth` would under-read by up to N.
- 08:45Z, **the plan's literal text replayed end to end.** A script pulled the 16 python blocks out of the Steps section of this file and applied them, as find-and-replace, to a `git archive` of `0842a859` in the scratchpad (the repo was not touched; `git status --porcelain -- src tests config skills` counts 0). Every find text matched exactly once. Step 1: ruff clean, the grep shows the three lines, six-file command `130 passed`. Step 2: `4 failed, 7 passed` with the four named tests, probe `turns=3072`, `turns=15000`, `worst of 50 = 3`, ruff clean. Step 3: `11 passed`, probe `turns=3`, `turns=19`, `worst of 50 = 1`, `tests/feeds` `218 passed` in 11.2 s, six-file `130 passed`, ruff clean. Mutants M1 to M12 as written in the 3e table: each failed exactly the tests the table names (M4 four tests, M6 in 10.9 s, M7 in 5.8 s, M12 in 3.7 s), and the restored text gave `11 passed`. This run used the test file as written in Steps (the `_one_ms_per_read()` helper), so the earlier scratch runs with inline clocks are superseded by it.
- `Dockerfile` copies `pyproject.toml`, `src/`, `alembic/`, `alembic.ini`, `skills/`, `config/`, `scripts/` (lines 11 to 27) and not `tasks/` or `tests/`, so the probe reaches a container only through stdin (caller's step 6).
