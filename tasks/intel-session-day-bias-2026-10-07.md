# Session and day frames on the Intel BIAS card (2026-10-07)

STATUS: implemented and pushed; waiting for the operator. Every gate in the CONTRACT passes.
Nothing is deployed and the go names no deploy.
LAST UPDATED: 2026-10-07T13:33:56Z
DONE:
- `56122271` the ruling, in `tasks/operator-rulings.md`.
- `9fca611b` the plan.
- `6f5b1b04` B1, the prefactor. Prompt hashes before and after: 30m `8b54d9e1...22fe20`, 4h
  `de7d2787...1eac7`.
- `7cc9ade4` and `dc197f80` B2, the red tests. The green code was written first and held back, so
  red was shown from an export of `dc197f80`
  (`git archive dc197f80 src tests pyproject.toml frontend/contract | tar -x -C <empty dir>`, then
  `PYTHONPATH=src python -m pytest tests/outlook tests/websocket -q --continue-on-collection-errors`
  inside it): 48 failed, 24 errors, 489 passed. The 489 are the 486 of the baseline and three new
  tests that pin what the candle frames keep.
- B3, the green code, in the commit that carries this line
  (`git log --oneline -1 -- src/booksmart/outlook/sessions.py`). 564 pass in `tests/outlook` and
  `tests/websocket`; the two prompt hashes are unchanged.
- F1, the frontend's red tests, in the commit that carries this line
  (`git log --oneline -1 -- frontend/src/features/intel/intelTime.test.ts`). In `frontend/`,
  `npx vitest run src/features/intel src/features/notify/NotifierEngine.test.ts src/services/datasource/MockDataSource.test.ts`:
  50 failed, 361 passed. The 50 are 48 new tests and the two existing asserts on the switch's
  glyphs, which now name four frames. Two new notifier tests pass at red by design: they pin that
  a session or day run raises no alert.
- F2, the frontend's green code, in the commit that carries this line
  (`git log --oneline -1 -- frontend/src/features/intel/intelView.ts`). In `frontend/`:
  `npx tsc -b` clean, `npx vitest run` 2,941 passed in 199 files, `npm run lint`, `npm run knip`
  and `npm run check:no-legacy-client` clean. One F1 test had its arrange corrected, not its
  assert: "a run on demand is named by the session it was asked in" set no clock, so it stood
  two hours past a New York open with no run and the card rightly called that open late. Its
  clock is now inside London.
- The full backend suite at `8a3e72e5`: 9,597 passed, 1 skipped, 26 deselected, exit 0.
- The close: ruff clean at `b321c1a6`; D640 (the feature) and D641 (the 4H relation wording) in
  `973386e2`; `git status --short -- config skills frontend/dist deploy` printed nothing;
  `trace-to-request` over the nine commits found nothing missing and nothing unasked, and one
  reading to confirm with the operator: a session run at an open reads the session that just
  closed to give the bias for the one that opened. `graphify update .` finished with exit 0.
- 2026-10-07T13:34Z, after the operator's second message of the day: the D641 fix as its own task
  (`tasks/outlook-4h-relation-wording-2026-10-07.md`), the session alert handed to the desktop
  session, and the candles check (OPEN 3, 4 and 6).
NEXT: nothing runs without the operator's word. On that word, dispatch `opus-code-reviewer` over
`6f5b1b04..b321c1a6` plus the D641 fix (`git log --oneline -1 -- src/booksmart/outlook/candles.py`)
(scope: `src/booksmart/outlook/`, `src/booksmart/websocket/server.py`,
`frontend/src/features/intel/`), report to `docs/intel-session-day-bias-code-review-2026-10-07.md`;
the deploy is `scripts/deploy.ps1`, after the review's fixes.
DECIDED: see `## DECIDED`. Entry 1 is the operator's. Entries 2 to 7 are recommendations of mine
that the operator went with (`tasks/operator-rulings.md`, 2026-10-07); they stay mine. The rest are
coding decisions I took for this task.
OPEN: see `## OPEN`.

## CONTRACT

**FROZEN:** 2026-10-07

Deliverables:

1. **A `session` frame.** A fact sheet, a prompt and a stored run for the session that is open
   (Sydney, Asia, London, New York). It runs by itself when a session opens and on the Generate
   button during a session.
2. **A `day` frame.** A fact sheet, a prompt and a stored run for the trading day that started at
   the 18:00 New York open. It runs only on the Generate button.
3. **The answer keeps its shape** on both frames: permission, confidence, summary, reasons, "what
   would change it", the same JSON and the same stored row. The facts change.
4. **A scheduled-releases fact family (E)** on both frames: timing only, never a direction.
5. **Two answer checks the validator enforces on the new frames:** "what would change it" cites at
   least one level (L) fact, and with a high-impact release still ahead inside the frame's window
   the confidence is not HIGH and "what would change it" cites that release.
6. **The BIAS card offers four frames**, 30m, 4H, Session and Day, with the session's name and the
   right run and stale wording for each.
7. **The 30m and 4H frames don't change**: the same prompts byte for byte, the same fact sheets, the
   same schedule.
8. **The records**: the ruling, this plan, one `Dnnn` row.

Done is decided by:

- `PYTHONPATH=src python -m pytest tests -q` with no new failure and more tests than the baseline.
- `python -m ruff check --no-cache src scripts tests` clean.
- In `frontend/`: `npx tsc -b`, `npx vitest run`, `npm run lint`, `npm run knip` and
  `npm run check:no-legacy-client`, with no new failure.
- The SHA-256 of `system_prompt('30m')` and of `system_prompt('4h')` is the same before B1 and
  after B3, and `tests/outlook/test_outlook_facts.py` passes with no edit.
- `git status --short -- config skills frontend/dist deploy` is empty when the work ends.

Anti-goals:

- No deploy inside this plan. The change reaches the running system only through
  `scripts/deploy.ps1`, which waits for its own word.
- No write under `config/`, `skills/` or `frontend/dist`, and no bare `npm run build`.
- No migration: `outlook_runs.frame` is free text.
- No change to the wording, facts, windows or schedule of the 30m and 4H frames.
- No entry, stop, target or size in any new prompt, and no direction read off a calendar release.
- No new topic, event type or WebSocket action. The `generate_outlook` action accepts two more
  frame values and the `OUTLOOK` event carries them.
- No notification rule for the new frames (the notifier's frame list belongs to the desktop task).
- No read, copy or print of `.env.prod` or `.env.staging`.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | `outlook_runs.frame` is free text with no check constraint | observed | `src/booksmart/core/booksmart_data_models.py:726`, `frame = Column(Text, nullable=False)` | 2026-10-07 |
| 2 | A minute bar is stored 120 seconds after it opens, at the 18:00 reopen too | measured | `select ..., extract(epoch from (created_at - timestamp)) from public.minute_bars where instrument in ('GCZ6','ESZ6','NQZ6') and timestamp >= now() - interval '6 days' and (timestamp at time zone 'America/New_York')::time in ('18:00','18:01')`: 24 rows, every one between 120.0 and 120.3 | 2026-10-07 |
| 3 | So a run that starts 150 seconds after a session opens reads the closed session's last minute bar, and at the 18:00 reopen it reads one bar of the new day with a bar age of 90 seconds | mechanism | premise 2, with `STALE_BAR_S = 600` at `src/booksmart/outlook/facts.py:34` and the load bound `ref - 60` at `src/booksmart/outlook/loader.py:200` | 2026-10-07 |
| 4 | `MarketHoursSpec.is_open` is false on Saturday, on Friday from the close, on Sunday before the open, on a holiday date and inside the daily break | observed | `src/booksmart/products/base.py:52-78` | 2026-10-07 |
| 5 | The product's four-session table is Sydney 21:00, Asia 00:00, London 07:00, New York 13:00 UTC | observed | `src/booksmart/websocket/hello.py:14-19` | 2026-10-07 |
| 6 | In the last 14 days the stored calendar held 6 high-impact USD rows, 2 GBP and 1 JPY, and `impact` is stored as text | measured | `select country, impact, count(*) from booksmart_data.news_items where kind = 'econ_event' and event_time >= now() - interval '14 days' group by 1, 2` | 2026-10-07 |
| 7 | An upcoming stored release carries the right UTC time: FOMC Meeting Minutes at 2026-10-07 18:00Z, which is 14:00 New York | measured | `select title, country, event_time from booksmart_data.news_items where kind = 'econ_event' and impact = '3' and event_time >= now()`; the parse fix is `962b6da7` | 2026-10-07 |
| 8 | `fetch_econ_events_between` returns an empty list when the store isn't ready, so an unreadable calendar and an empty one look the same to a caller | observed | `src/booksmart/news/store.py:285-287` | 2026-10-07 |
| 9 | Large-print rows per day are at most about 650 on ES, 170 on NQ and 30 on GC | measured | `select instrument, date_trunc('day', ts), count(*) from public.large_trade_alerts where ts >= now() - interval '5 days' group by 1, 2`: ESZ6 630, 655, 501; NQZ6 82, 171, 159; GCZ6 32, 14, 13 | 2026-10-07 |
| 10 | So a 72-hour prints read is about 2,000 rows at most | mechanism | premise 9, three days of ES | 2026-10-07 |
| 11 | `size_ratio` returns nothing with fewer than 10 earlier candles, so it can't size a session against the same session on earlier days from a 10-day window | observed | `src/booksmart/indicators/candles/model.py:197-202` | 2026-10-07 |
| 12 | The validator refuses any number or clock time in an answer that isn't in the fact sheet's text | observed | `src/booksmart/outlook/validate.py:96-110` | 2026-10-07 |
| 13 | The service's test fake for the model call takes positional arguments only, and one test pins the call as four positionals | observed | `tests/outlook/test_outlook_service.py:73`, `:180` | 2026-10-07 |
| 14 | Nothing outside `prompt.py` names `USER_TEMPLATE`, `USER_TEMPLATE_4H`, `GUIDE` or the shared prompt blocks | measured | `grep -rn "USER_TEMPLATE\|bp\.GUIDE\|prompt\.GUIDE\|_SHARED_" src tests scripts --include=*.py`, less `prompt.py` itself: 0 lines; the healthy case for a user is `bp.TIMEFRAMES` at `tests/outlook/test_outlook_prompt.py:9`, which the same search shape finds | 2026-10-07 |
| 15 | The `generate_outlook` action accepts a frame only when it is a key of `schedule.CLOSES` | observed | `src/booksmart/websocket/server.py:1605` | 2026-10-07 |
| 16 | The client names the two frames in eight places outside tests | measured | `grep -rn "'30m' \| '4h'\|\['30m', '4h'\]\|\['4h', '30m'\]\|=== '30m' \|\|" frontend/src`, less test files: `intelTime.ts:19`, `intelView.ts:54`, `BiasCard.tsx:31`, `outlookRun.ts:12` and `:19`, `useOutlook.ts:161`, `wording.ts:9`, `store/notifications.ts:27`, `types/events.ts:529` | 2026-10-07 |
| 17 | Daylight time changes fall on a Sunday morning, when the market is closed, so no session window holds a clock change | mechanism | premise 4; the United States changes clocks at 02:00 on a Sunday | 2026-10-07 |

## Sessions

A trading day runs from the 18:00 New York open to the 17:00 break. Inside it:

| Session | Starts | Ends |
|---|---|---|
| Sydney | the 18:00 New York open | 00:00 UTC |
| Asia | 00:00 UTC | 07:00 UTC |
| London | 07:00 UTC | 13:00 UTC |
| New York | 13:00 UTC | the day's end, 17:00 New York |

Sydney is two hours in summer and one hour in winter. No session crosses the daily break. A session
open is scheduled when the market is open at that instant, so Friday 18:00 and Saturday 00:00 UTC
run nothing and Sunday 18:00 runs the Sydney read.

## Fact sheets

| Family | Session frame | Day frame |
|---|---|---|
| S | price and phase; the session's clock; the average range of this session over earlier days and a quarter of it | price and phase; the day's clock and the open session; the average day range, a quarter of it, and the share today has used |
| C | last closed session, the one before it, last closed day, last closed 4h and 1h, the day and session relation, the forming session | each completed session of today in order (the last closed one when none), the forming session, the forming day, last closed day, last closed 4h |
| F | each completed session of today (the last closed one when none), the forming session, the last 60 minutes, the trading day total | the trading day total, each completed session, the forming session |
| B | the 30m frame's book facts, unchanged | none |
| P | net of the last closed session, net of the forming session, the five largest clusters since the last closed session opened | net of each completed session, of the forming session and of the day, the five largest clusters of the day |
| L | last closed session high, low and close; trading day so far; prior trading day | day high and low with the time and the session that made each; day open; prior trading day |
| E | high-impact USD releases inside the open session, one fact per release time | the same inside the trading day |

Rules the builders follow:

- A session counts as closed when its end is at or before the request instant. The session that
  holds the request instant is the forming one. Inside the daily break no session is forming.
- A session or a day whose window starts before the loaded bars do is left out of every average,
  because its range is cut short by the load.
- An average range needs three earlier samples and states its count. With fewer, the sheet says
  there is no average.
- A session whose window starts before the prints read does gets no prints fact, never a zero.
- A sheet built without calendar rows says the calendar wasn't read. It never says "no release".

## Steps

Backend baseline before B1: `PYTHONPATH=src python -m pytest tests/outlook tests/websocket -q`.

**B1, prefactor. No test file changes.**

- `facts.py`: split `_candle_fact` so the candle sentence takes a ready size sentence
  (`_add_candle`); split `_forming_candle` so the sentence takes a label and its bars
  (`_add_forming`); pull the delta-and-price agreement words out of `_flow_facts` (`_agreement`);
  split `_prints_facts` into the net fact (`_prints_net`) and the clusters (`_prints_clusters`);
  pull the prior-trading-day level fact out of `_level_facts` (`_prior_day_level`).
- `prompt.py`: the fact-ID list, the channels block, the HIGH line, the summary order, the closing
  rules and the request line become per-frame slots; the two candle frames fill them with the text
  they have now. `USER_TEMPLATE_4H` folds into one template.
- `schedule.py`: `next_refresh` and `latest_close` read a date's marks from one helper
  (`_marks_on`).
- Verify: the two prompt hashes are unchanged
  (`PYTHONPATH=src python -c "import hashlib; from booksmart.outlook import prompt as p; [print(f, hashlib.sha256(p.system_prompt(f).encode()).hexdigest()) for f in ('30m', '4h')]"`),
  `PYTHONPATH=src python -m pytest tests/outlook tests/websocket -q` passes with
  `git diff --stat -- tests` empty, and ruff is clean on the three files.

**B2, red. Tests only, committed alone.**

- `tests/outlook/test_outlook_sessions.py`: the four windows in summer and winter hours, and the
  three UTC opens equal to `hello.SESSIONS`.
- `tests/outlook/test_outlook_horizon_facts.py`: session and day sheets from synthetic minute bars.
  The assertion that must fail first: `build("GC", inputs, "session").timeframe` names the open
  session, where today an unknown frame reads as 30m.
- `tests/outlook/test_outlook_schedule.py`: session opens as marks, the Friday and weekend rule,
  the run instant, and `day` never armed.
- `tests/outlook/test_outlook_prompt.py`, `test_outlook_validate.py`, `test_outlook_models.py`,
  `test_outlook_service.py`, `test_outlook_loader.py` and `tests/websocket/test_outlook_actions.py`:
  the new frames' prompts, the two answer checks, their pass-through, the calendar read, and the
  action accepting `session` and `day`.
- Verify: each new test fails for its stated reason; the tests that existed still pass.

**B3, green.**

- `src/booksmart/outlook/sessions.py`: the windows of one trading day, pure epoch arithmetic.
- `facts.py`: the two builders, `FactSheet.checks`, the frame tables.
- `loader.py`: `SheetInputs.events` and the calendar read for the two frames.
- `prompt.py`: the two guides and request lines.
- `validate.py`, `models.py`, `service.py`: the two checks and their pass-through.
- `schedule.py` and `service.py`: session opens as marks, `SCHEDULED`, the tick arming them.
- `websocket/server.py`: the action checks the frame against `facts.VIEWS`.
- Verify: `PYTHONPATH=src python -m pytest tests/outlook tests/websocket -q`, then the full suite
  and ruff, then the prompt hashes again.

**F1, red, and F2, green (frontend).**

- Types: `Frame`, `OutlookFrame`, `BiasFrame` and the `OUTLOOK` event gain `session` and `day`; the
  candle grid keeps its own two-frame type.
- `BiasCard`: four options on the frame switch, a hint per frame.
- Wording and lines: the session's name from the run (a scheduled run from its open, an on-demand
  run from its `asOf`); "at the London open" for a scheduled session run; no next-run line and no
  stale suffix on the day frame; a day run belongs to the trading day it was asked in.
- `useOutlook`: the running-frame check accepts the four frames.
- Verify: `npx tsc -b`, `npx vitest run`, `npm run lint`, `npm run knip`,
  `npm run check:no-legacy-client`.

**Close.** The full gates, the `Dnnn` row, `graphify update .`, `trace-to-request`, the push.

## DECIDED

1. **The day starts when the market opens**, the 18:00 New York open. Operator, 2026-10-07.
2. The Generate button stays on the session frame. Mine; the operator went with it.
3. The answer keeps its shape and the facts change; the day read refers to the sessions that have
   passed. The operator's direction, with the fact table above as my reading of it.
4. An events family (E) is in the first version of both frames. Mine; the operator went with it.
5. The book is dropped from the day frame and is context only on the session frame. Mine; the
   operator went with it.
6. New York runs to the market close and Sydney starts at the 18:00 reopen. Mine; the operator went
   with it.
7. Otherwise the four-session UTC table. Mine; the operator went with it.

Coding decisions, mine:

8. **The scheduled session run starts 150 seconds after the open**, the settle delay the candle
   frames use, so the closed session's last minute bar is stored (premises 2 and 3). Its stored
   `close_at` is the session-open instant.
9. **A session is closed at its end, with no settle delay**, so the forming session is the one that
   holds the request instant, which is the rule the card uses to name an on-demand run. A request
   in the first minute after a boundary reads the closed session without its last minute bar.
10. **Releases are high-impact USD rows only.** All three products are priced in dollars, and the
    other three currencies would add half as many capped windows again (premise 6). The fact names
    the currency, so the scope is visible in the sheet.
11. **The two answer checks are enforced by the validator, not only asked for in the prompt.** The
    sheet carries them as `FactSheet.checks` and they travel as keyword arguments, which are empty
    for the candle frames, so the existing four-positional call is unchanged (premise 13).
12. **The session and day builders live in `facts.py`**, beside the sections they share with the
    candle frames. A second module would need a lazy import to reach `build`. The session windows
    are their own module because the schedule could share them later and the tests pin them alone.
13. **The lookback is 10 days for both frames**, the 4H frame's, whose load cost is already paid in
    production. It gives about six earlier samples of a session.
14. **Prints are read over 72 hours on the session frame and 24 on the day frame** (premise 10), so
    Sunday's open still reads Friday's New York prints.
15. **No "Session and 1h relation" fact.** The relation words say one candle sits inside the other,
    which is false for a 1h candle after the session closed. The prompt's warning rule covers the 1h.
16. **A sheet with no calendar rows passed in says the calendar wasn't read**, and the loader passes
    none when the store isn't ready (premise 8).
17. **Review need check: a review is needed, once, before the deploy.** The change reaches the
    running system (a scheduled model call four times a day on each product), and the prompt
    wording carries correctness a test can't show. Scope: `src/booksmart/outlook/`, the
    `generate_outlook` action, and `frontend/src/features/intel/`. It is not run inside this plan,
    because the deploy isn't; it is OPEN item 1.
18. **Test bar: the committed red-then-green pair.** The outlook isn't on the signal and emission
    path, risk and sizing, or data integrity, so the full mutation routine doesn't apply.

## OPEN

1. The pre-deploy review (`opus-code-reviewer`) and the deploy itself. Both wait for the operator.
2. The prompt wording for the two frames and the card's new labels are drafted by me and reported
   back; the operator may change them.
3. Notifications for a session or day bias change. The operator asked for the session frame's on
   2026-10-07 (`tasks/operator-rulings.md`). The desktop session owns the notifier's files and took
   it into its fix batch as D-64 of `tasks/desktop-app-2026-10-07.md`; it sends the sha when the
   batch lands. Its tests flip the two cases of this plan's F1 that pin silence for a session and a
   day run.
4. Closed. The 4H frame's candle-relation sentences named the wrong candles in four cases of nine.
   Fixed on the operator's word as its own task, `tasks/outlook-4h-relation-wording-2026-10-07.md`
   (D641), so the pre-deploy review's range now ends at that fix.
5. Nobody has looked at the card in a browser. The four buttons fit by the stylesheet (the card's
   head wraps), which is a reading of the CSS and not a look.
6. The candles specialist's redo, and what the four frames can take from it (operator, 2026-10-07).
   **No redo is on disk as of 2026-10-07T13:34Z**: no ruling, plan, brief or `Dnnn` row names one
   (`grep -i candle` over the rulings after 2026-10-04, the task files of the last two days and
   `docs/work-inventory.md`), the `candles-specialist` branch has no commit outside `main`
   (`git log main..candles-specialist` is empty, last commit 2026-09-28), and neither peer session
   is working on it (both answered: large trades, and the desktop app). So there is nothing to
   compare against yet. What is already true, and decides what the redo reaches by itself:
   - The frames don't carry their own candle reading. `outlook/candles.py` re-exports the
     specialist's model (`classify_candle`, `shape_of`, `lean_of`, `flow_state`, `size_ratio`,
     `MIN_COVERAGE` from `indicators/candles/model.py`), so a redo of the states, the leans or the
     size measure changes every frame's C facts at the same deploy with no outlook edit.
   - `tests/outlook/test_outlook_candles.py` pins the outlook's nine relation states equal to the
     model's `relate`, so a redo that renames or adds a relation state fails there by design.
   - What a redo doesn't reach by itself is the wording: the four system prompts name
     `SELLERS_IN_CONTROL` and `BUYERS_IN_CONTROL` in rule 2 and name the relation facts in rule 1
     (`outlook/prompt.py`), and the nine relation sentences are the outlook's own. A renamed or
     new state needs those lines changed, and that wording is the operator's.
   - Anything the redo adds beyond the single-candle model (a multi-candle pattern, a level read,
     a new finding field) reaches a frame only if a fact is written for it.
   Trigger: the redo's plan exists. Owner: this plan's session, or the redo's planner, who should
   read this item.
7. **The redo the operator meant is the large trades specialist's** (their second message,
   2026-10-07: "its already pushed, in the large trades specialist analysis session next door";
   nothing pushed that day touches the candles specialist, and item 6 stays as the note for a
   candles redo). The redo is D642: `indicators/large_trades/study.py`, merged at `09c98775`.
   What the frames' P facts have today: a net per window (buyer and seller count and volume) with
   a lean at 3 prints and a 0.20 net share, and the five biggest clusters with their distance from
   price (`facts.py`, `_prints_net` and `_prints_clusters`). What the study measures that they
   don't, per window: each side's volume-weighted average price against the last price (which
   side is in profit), the change against the window before it (BUILDING, FADING, FLIPPED,
   STEADY), the run of same-side prints and whether it follows a flip, prints joined into orders,
   the largest print as a multiple of the floor, the rate per hour, and the time since each
   side's last print. Nothing reaches a frame by itself: the outlook reads prints from the
   database through its own loader and doesn't call the study.
   What the study's own measurement says (plan `tasks/large-trades-study-2026-10-07.md`, "The
   measurement's result"), which bounds what a prompt may claim: the net lean has no measured
   edge at 60 minutes (holdout +0.039 T3, z +0.54), and leans whose side is out of profit scored
   above those in profit in both halves (+0.111 and +0.065 T3), reported and not tested.
   Options, mine, for the operator:
   - A. Add the position measure to each P net fact (average price of the large buys and of the
     large sells, and which side is in profit at the last price), as a fact with no lean. Small,
     descriptive, the same on all four frames.
   - B. A plus the change against the window before and the run. More of the study's reading; a
     longer P family on the session and day sheets, which already carry a net per session.
   - C. B plus one prompt line per frame that says how to weigh a side that is under water.
     Not recommended now: the measurement doesn't support either direction for it yet.
   - D. Nothing. The frames keep their own print facts.
   In every option the prompt's sentence "Several large prints on one side near price back that
   side" stands against the measurement: it tells the model to lean on what measured as no edge.
   Softening it is a wording change on all four prompts, and the 30m and 4H ones move their
   hashes. The lean thresholds differ too (0.20 here, 0.33 in the study).
   Recommendation, mine: A, and bring the P facts' lean share to the study's 0.33 so one print
   read doesn't lean on the card and stay neutral in the specialist. Waits for the operator.
