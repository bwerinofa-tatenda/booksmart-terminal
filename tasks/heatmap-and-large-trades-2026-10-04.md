# Heatmap patchiness and missing large trades: first measurements

```
STATUS: TRACK A IS DEPLOYED (2026-10-04T11:36Z, D623) AND COMPLETE: THE LOOK AT THE ES CHART PASSED AT 14:04Z (`tasks/chart-large-trades-c7-look-2026-10-04.md`); TRACK C'S FIX IS DEPLOYED ON ALL THREE PRODUCTS (2026-10-04T09:47Z, D622), took market events on all three from the reopen at 22:00Z (its check C7 passed at 22:05Z), and has its first cash session on 2026-10-05. The go for item 2 came on 2026-10-04 ("ok continue with item 2 do everything that can be done now without mondays session, where decisions are needed you can go with your recommendations"); the go for track C came earlier the same day ("proceed, lets finish this task - deploy if you need to"). Both are in `tasks/operator-rulings.md`. The live state of track C is the STATUS block of `tasks/queue-overflow-fix-2026-10-04.md`. Priorities 1 and 2 of the operator's order of 2026-10-04.
LAST UPDATED: 2026-10-05T11:14:31Z (pasted), the handover as the dispatching session closes. Before that, all on 2026-10-04: 22:07:56Z (pasted), after track C's C7 passed, 11:42:14Z, after track A's deploy, and 11:33:37Z, when the review's fix leg returned.
DONE: the four measurements below, all read-only, against the database and the product logs (`d9a4674d`). The overflow diagnosis, `tasks/queue-overflow-diagnosis-2026-10-04.md`, with its harness and outputs beside it (`cee93381`): the feed consumer costs six event-loop iterations per event, and it pins when the loop thread is short of CPU; what starves the thread is best supported (the host) and not measured. The probe for the cash open as a script, one round run (`f23328e1`). The fix plan from `opus-planner`, `tasks/queue-overflow-fix-2026-10-04.md` (`22d37bad`): three phases (prefactor, red, green), a batched stream on `NatsFeed` reached from a new `feeds/idle_ticks.py`, written against `0842a859` so its line citations resolve with `git show 0842a859:<path>`. That plan is implemented, reviewed and deployed (D622); its own STATUS carries the shas. The eviction question is answered by `sonnet-investigator` in `tasks/large-trade-eviction-signal-path-2026-10-04.md`: a trade the queue evicts never reaches `LargeTradeTracker`, and the alert row, the mechanical large-trade dimension, the `LARGE_TRADE` trigger and the bias tracker all read that one object's memory, so it is lost to the signal path too (mechanism, read at `56b674d3`; I checked the three call sites). The tape is complete because the recorder has its own NATS subscription. Its loss counts are reproduced by `tasks/queue-overflow-diagnosis-2026-10-04/tape-vs-alerts.sql`, which is also Monday's check: floor prints with no alert row in the cash sessions of 2026-09-30, 10-01 and 10-02 were ES 0, 19 and 98 of 860, 705 and 607; NQ 51, 39 and 62 of 219, 168 and 122; GC 0, 0 and 7 of 14, 9 and 25. The frontend baseline at `3b0c2ca1`: `npx tsc -b` exit 0, `npx vitest run` 201 files and 2,733 tests passed. The track A plan from `opus-planner`, `tasks/chart-large-trades-session-2026-10-04.md`: two phases (red, green), a ring of 8,000 for large trades alone, a client pager at 500 rows a request, and no server or render change; I read it against the source and its premises held. Its decision row is D623 (`e893c533`) and its CONTRACT is frozen. Track A is implemented by `sonnet-implementer-high` on branch `chart-large-trades` in the worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-chart-large-trades`: red `1e307ef8`, green `1b14d323`, the whole frontend suite at 201 files and 2,739 tests passed, `npx tsc -b` exit 0 (`tasks/chart-large-trades-implementer-report-2026-10-04.md`). The pager's rule run against the live history API in each product container paged exactly the stored rows on six of six runs (`b4c1f041`). Track A's code review, `docs/chart-large-trades-code-review.md` (`fa83ef6a`): no blocker and no major, four of 15 mutants survived. The fix leg closed those gaps on the branch with three tests (`dd435e49`) and three comment corrections (`ffdc77d8`); the whole suite there is 2,742 passed and `npx tsc -b` exit 0. Track A is on `main` as `43179b59`, `ad03a5f2`, `f2336926` and `023585cf`, and deployed by `scripts/deploy.ps1 -Force` (11:35:42Z to 11:38:51Z, exit 0); the served bundle is the new one, and the product images kept the same layers, so the backend code did not change.
NEXT: HANDOVER, written 2026-10-05T11:12:04Z (pasted). The operator is closing the dispatching session to free memory ("sounds like its safe to close this session"). Everything of it is committed and pushed, and it holds no running leg, job or lock. Its three scheduled wakes (13:23Z and 20:07Z on 2026-10-05, and 06:58Z on 2026-10-06) die with it, so a new session or the operator takes these, in time order, all on 2026-10-05 except the last:
  1. 13:25Z, read-only, one command: the cash-open probe of track C. `tasks/queue-overflow-fix-2026-10-04.md`, NEXT item 2. No heavy run on this host from 13:25Z to 20:00Z.
  2. After 14:00Z: the look at the lesser mark of the Medium release ISM Services PMI on the chart. `tasks/news-marks-missing-2026-10-04.md`.
  3. After 20:00Z: track C's two queries, the same NEXT item 2. Their numbers decide track B and track D, and heatmap phase B.
  4. From 20:00Z to 20:55Z, the whole frontend suite on `main`; then, from 21:00Z to 22:00Z, the one deploy the operator confirmed for the CME daily break, attended, and the looks after it. `tasks/heatmap-look-plan-2026-10-04.md`, NEXT items 1 and 2, holds the preconditions, what ships (D628, D630, the Events label, the news card's D631 and D632), which sessions to tell, and the three looks. Two changes since that list was written, both from the sessions' own messages at about 11:15Z: the volume profile branch is merged into `main` on the operator's go (merge commit `91e011f3`, on `origin/main` as checked at 11:17:18Z, pasted), so its research code ships too (D633, no live behaviour change by its session's account; reverting it is `git revert -m 1 91e011f3`), and the chart shift (D629, branch `chart-shift`) stays off `main` until the deploy has ended. A third, added by session `booksmart-terminal-0d` at 2026-10-05T11:41:37Z (pasted): the news card's D634 is on `main` at `2bc63abb`, frontend only, so it ships too, and a news card then reads an inflation or policy-rate print above its forecast as `missed fc by` in red (reverting it is `git revert 2bc63abb 3a6c89d9`). Derive the list again from the Dockerfile's paths at deploy time. The other sessions were told in the turn of this handover that no "deploy ended" message comes from the closed session: they hold heavy jobs from 20:55Z until that message from whichever session deploys, or until 22:00Z with the deploy guard at 0. The looks need the operator's logged-in browser tab. If no session runs it tonight, nothing breaks: the changes stay on `main` and ship with the next deploy from any session. **Owner, ruled 2026-10-05T19:56:37Z:** the operator said "the redeploy can be owned by the intel redesign session", which is `booksmart-terminal-dd` (`tasks/operator-rulings.md`, 2026-10-05, "the redeploy belongs to the intel redesign session"). The ruling names the owner and no time, so whether that session deploys in tonight's break or with its own task's deploy is its plan's to say (`tasks/intel-redesign-part2-2026-10-05.md`), and the hold above stands until it says. Written here by session `booksmart-terminal-0d`.
  5. 2026-10-06 at 06:58Z, read-only: the news fix's log read. `tasks/news-marks-missing-2026-10-04.md`.
  Waiting on the operator, none of it urgent: the legend wording for heatmap phase B (three options, I recommended the second), and the two talks put off on 2026-10-05 (planning track B, and the alert age limit). After the deploy: remove the junction with `cmd /c rmdir D:\bs-worktrees\bs-heatmap-look\frontend\node_modules`, then the worktree and the branches `heatmap-look-a` and `delta-scale-12`.
  The text below is as it stood before the handover. no leg is running. For track A, the operator's look at the ES chart at 1m (the plan's check C7; the reference rows are in the track A plan). That deploy recreated the three products a second time today, and it moved the `:rollback` image tags onto the build that already holds track C's fix, so a track C rollback needs the tags put back first; the command is in track C's STATUS. Track C's C7 passed at 2026-10-04T22:05Z; its next step (the probe at 2026-10-05 13:25Z, then the cash-session queries after 20:00Z) is in `tasks/queue-overflow-fix-2026-10-04.md`, with one rule for that day in its OPEN 11: no heavy run on this host between 13:25Z and 20:00Z. Added 2026-10-05T06:09:30Z (pasted): planning track B ahead of that result was put to the operator and put off ("must we do this now? we will chat about 5 bring it up when we've cleared more items on the list"), and I read the same deferral as covering the design talk on the alert age limit (OPEN, item 1 of the eviction report). Both are raised again when the list is shorter; the record is `tasks/operator-rulings.md`, 2026-10-05. The heatmap look's phase A (D628, the session veil) has its go from the same message, and its state is the STATUS block of `tasks/heatmap-look-plan-2026-10-04.md`.
DECIDED: the order of attack below, mine (D298), put to the operator 2026-10-04. The diagnosis runs without a go because it is read-only (ruling 2026-09-23); it runs on a general-purpose agent on Opus 5.5, since no route is ruled for a diagnosis and it needs judgement. Its effort is xhigh, which I did not choose: the Agent tool takes no effort and a general-purpose agent inherits the session's (read from the agent transcript's `"effort"` field after the operator asked, 2026-10-04). That is one tier above what reviews and small plans run at, and above the Sonnet-at-high the operator named for the 2026-09-30 investigation. The route for later investigations was ruled the same day: `sonnet-investigator` (Sonnet 5.5 at high) for facts and `opus-diagnoser` (Opus 5.5 at high) for a root cause, both pinned in `.claude/agents/` (`tasks/operator-rulings.md`, 2026-10-04, pinned agents). The run already going stays on its inherited route; it isn't restarted. After the diagnosis (2026-10-04, mine, D298): the plan covers the batch consumer alone. It helps under every outcome the probe can return, and it needs no decision from the operator. The sampler change on NQ (lower rate at all times, or shed ticks when the loop is behind) is a product decision about the live heatmap, and whether it is needed depends on a number nothing has measured, so it waits for the probe at the cash open with the batch consumer live. Track B waits for one cash session with the batch consumer live: the diagnosis measured trade protection as harmful without it (the trade stream arrives late), and a queue that doesn't overflow evicts nothing. The plan's read (2026-10-04, mine): I checked its design against the source at `0842a859` (one queue object for the feed's life, the imports the new method relies on, the consumer loop and its `try/except`, the `feed_task` nothing awaits) and found nothing against it. Review need check, the planner's and I keep it: needed, one `opus-code-reviewer` pass before the deploy, because the change is on the live emission path of all three products and its call site in `main.py` has no test. Item 2's scope after the go of 2026-10-04 (mine, D298: the operator went with decisions I recommended and did not spell the scope out). Track A runs through to a deploy today with the market closed, because a chart change does nothing until it is served. The eviction question runs now, read-only. Track B stays held for one cash session with the batch consumer live, and D622's gate 1 comes ahead of it if a product still pins. Track A covers the large-trade overlay alone, with no visual change; the shared cap of 250 stays for raw trades, absorption, sweeps and level reactions. Review need check for track A: needed, one `opus-code-reviewer` pass before the deploy, because the SPA is served live.
OPEN: whether the batch consumer alone stops the overflow. The plan repeated the diagnosis harness: a batching consumer beat today's in the typical run, every one still dropped from a pinned queue at one ninth of a CPU, and the harness has two states under dilation, so the sizes I gave the operator from the diagnosis (3, 15 and 124 times) are withdrawn; the design rests on loop turns per event (6 today in the container, 3 per 1,024 planned). The cash session with it live decides. Closed 2026-10-04T22:05Z: the running consumer took trades on all three products from the reopen (track C's check C7, in its DONE). How short of CPU the loop thread runs in busy hours, as a number (the probe above). What takes the host's CPU and memory then; the host had about 1.2 GB available on an idle Sunday, and capacity is the operator's call. Eight "NATS error: " lines with an empty message near 15:21Z on 2026-10-02, not traced. From the eviction report, three items. (1) The mechanical large-trade dimension and the `LARGE_TRADE` trigger take the newest of the last ten alerts with no age limit; two of five cash-session signals with that trigger read an alert the tape had already passed (observed, n = 5), one of them 23 minutes old. `docs/mech-dimension-feasibility.md` section 6 defines the window as those ten alerts, so this is a design question for the signal path and the operator's, not a defect on the record. (2) ES 2026-09-30 lost no print and still handed the signal path an older alert in 5 of 23 attempts: the consumer ran behind the tape and caught up, so lag is a second way the dimension reads old data. (3) Which of three causes kept each lost print from the tracker (queue eviction, the NATS pending limit before the queue, the market-hours and capture-boundary gates) is not separated; the totals agree in size with eviction. All three sit before the tracker, so Monday's run of `tape-vs-alerts.sql` measures their sum. Whether D594's step 5.5 was ever read: the overflow continues after it shipped. Track D also takes the OPEN list of `tasks/heatmap-grey-bands-2026-10-04.md`, the grey-band investigation of 2026-10-04, which explains the dark sections and the grey veil on the heatmap and holds the options for the draw rule.
```

## Plan of attack

| Track | What | Kind | Waits for |
|---|---|---|---|
| A | The chart keeps a whole session of large trades, not the newest 250 | Frontend, small | A go in words |
| B | The queue never evicts a trade while it holds a quote or book update to evict | Backend, small, signal path (full mutation routine) | A go in words |
| C | Why the queue overflows, then a plan to stop it | Read-only diagnosis, then a plan | Nothing for the diagnosis; a go for the fix |
| D | What still looks wrong on the heatmap once C is live (NQ's partial columns, the dim treatment) | Measurement, then a decision | C deployed and one cash session |

**Done means**, measured over one cash session with the M3 and M4 queries below: no trade evicted
and alerts equal to tape prints at the floor on all three products; dimmed plus crossed-book columns
at or under 2% on each product (GC's range before the repair was 1.2 to 2.3%); and the chart showing
the full session's large trades on ES.

## What was asked

1. The heatmap must be smooth and visually clean on all products; NQ is especially patchy.
2. Large trades on ES and NQ show for a few hours and stop. The operator's hypothesis: they only come
   in the New York session.

## Measurements (2026-10-04, stack up, market closed)

Every number is **measured**, by the query described, on 2026-10-04.

### M1. Large-trade alerts exist in every hour, and cluster in New York hours

`public.large_trade_alerts`, 2026-09-21 to 2026-10-02, grouped by New York hour. ES: 6,015 alerts,
of which 5,424 (90%) fall in 08:00 to 16:59 ET; overnight hours carry 18 to 75 each across ten
days. NQ: 2,203 alerts, 1,618 (73%) in the same hours. GC: 343. So the operator's hypothesis holds
in part: overnight there are few large trades to show, about 5 an hour on ES.

### M2. The chart holds only the newest 250 large trades

`frontend/src/features/chart/overlays/data.ts` sets `RING_CAP = 250`, and `overlays/hydrate.ts`
requests `large_trades` with `limit: RING_CAPS.ring`; the server returns newest first
(`history_api.py`, `order_by(ts_col.desc()).limit(limit)`). Span of the newest 250 alerts at the end
of each session, trade date starting 18:00 ET:

| Trade date | ES alerts | ES hours shown | NQ alerts | NQ hours shown | GC alerts |
|---|---|---|---|---|---|
| 09-21 | 558 | 3.6 | 277 | 10.3 | 21 |
| 09-22 | 356 | 6.5 | 186 | all | 37 |
| 09-23 | 548 | 4.8 | 219 | all | 35 |
| 09-24 | 428 | 6.1 | 263 | 16.0 | 32 |
| 09-25 | 519 | 4.8 | 151 | all | 29 |
| 09-28 | 573 | 4.4 | 209 | all | 65 |
| 09-29 | 360 | 7.3 | 221 | all | 19 |
| 09-30 | 1,118 | 1.0 | 294 | 9.5 | 37 |
| 10-01 | 852 | 3.1 | 232 | all | 29 |
| 10-02 | 703 | 5.3 | 151 | all | 39 |

ES exceeds the cap every day, so its chart shows 1 to 7 hours of large trades. NQ exceeds it on
three days of ten. GC never does, which is the control: the product that looks right is the one
under the cap.

### M3. The backend loses large trades in the busy hours

Stored tape prints at the product's floor (`public.trades`, `source = 'live'`, ES 25, NQ 15, GC 20)
against alerts, per trade date:

| Trade date | ES tape | ES alerts | NQ tape | NQ alerts | GC tape | GC alerts |
|---|---|---|---|---|---|---|
| 09-28 | 559 | 559 | 219 | 205 | 64 | 64 |
| 09-29 | 533 | 360 | 245 | 221 | 19 | 19 |
| 09-30 | 1,118 | 1,118 | 355 | 294 | 37 | 37 |
| 10-01 | 871 | 852 | 287 | 232 | 29 | 29 |
| 10-02 | 801 | 703 | 237 | 151 | 50 | 39 |

By hour, every shortfall sits in 12Z to 15Z or 19Z to 20Z (one in 07Z), the hours the event queue
overflows. Worst: NQ 10-01 14Z, 28 tape prints and 1 alert; ES 09-29 19Z, 196 tape prints against 39 alerts. The NQ log's
`large_trade.pipeline_observability` line at 2026-10-02T15:59Z carries
`dropped_from_queue_by_type: {"bbo": 910204, "mbp": 22504413, "trade": 527598}` since the
2026-09-30 start: 527,598 trade events evicted before the tracker saw them. The tape is complete
where the tracker isn't, so the recorder doesn't lose what the queue evicts.

The two tables can't be joined on `trade_id` (zero matches on 10-02), so the comparison is by count.

### M4. Heatmap flags in the cash session, either side of the book repair

`public.heatmap_columns`, lowest tier, 13:30Z to 20:00Z, flags read from header byte 5
(`get_byte(frame, 5)`; byte 37 is `diverged_fraction`, not the flags). Percent of columns:

| Product | Date | Unconfirmed (dimmed) | Diverged (undimmed since D620) | Partial | Unseeded (blank) |
|---|---|---|---|---|---|
| NQ | 09-28 | 78.9 | 62.9 | 20.3 | 0.1 |
| NQ | 09-29 | 0.5 | 99.0 | 35.9 | 0.1 |
| NQ | 09-30 | 18.0 | 33.9 | 29.7 | 0.7 |
| NQ | 10-01 | 24.3 | 38.5 | 28.3 | 0.4 |
| NQ | 10-02 | 36.4 | 47.4 | 43.2 | 0.4 |
| ES | 09-29 | 0.0 | 0.9 | 0.0 | 0.0 |
| ES | 10-01 | 12.9 | 6.6 | 0.0 | 1.2 |
| ES | 10-02 | 24.0 | 13.4 | 0.0 | 0.4 |
| GC | 09-29 | 0.0 | 1.6 | 0.0 | 0.0 |
| GC | 10-01 | 0.0 | 2.3 | 0.0 | 0.0 |
| GC | 10-02 | 26.3 | 17.9 | 0.0 | 0.3 |

D621 deployed 2026-09-30T07:49Z. It cut NQ's crossed-book share from 99% to 34 to 47%, and it turned
each overflow into a dimmed stretch: a quarter of the cash session on ES and GC on 10-02, a third on
NQ. The repair can only fire once the queue has drained, so while the overflow lasts the column
stays dimmed. `FLAG_PARTIAL` appears on NQ only, on 20 to 43% of columns, and wasn't looked at.

## Reading

**Mechanism**, not measured as a whole: both symptoms come from the event queue overflowing in the
busy hours. Evicted book updates make the heatmap wrong or dimmed (M4); evicted trades never become
alerts (M3). D621 repairs the book after the fact and doesn't stop the loss. D594 shipped on
2026-09-27 and the overflow continues (35.7 million drops on NQ in three sessions), so the BBO
sampling in the recorder didn't relieve the queue.

The chart's 250 cap (M2) is a separate, frontend cause, and it alone explains "a few hours" on ES.
