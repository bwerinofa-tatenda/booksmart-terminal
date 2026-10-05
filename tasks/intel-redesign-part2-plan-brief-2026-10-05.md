# Intel redesign, part 2: the planner's brief

Written on 2026-10-05 by session `booksmart-terminal-dd` for one `opus-planner-xhigh` run. Where
this brief and your own instructions differ, this brief wins: it carries a ruling that is newer
than the definition your run may have loaded.

## 1. What to produce

One file: `tasks/intel-redesign-part2-plan-2026-10-05.md`, in the shape your definition gives. That
is the status block, `## CONTRACT` with its `**FROZEN:** YYYY-MM-DD` placeholder, Premises,
Decisions, Steps, Risks and escalation, and Working notes. Create it first, with only the status
block, and add to it as each section is finished.

You write nothing else. No source, no test, no config, no migration, and no edit to any other file
under `tasks/` or `docs/`. Don't commit; the dispatching session commits the plan.

The plan covers part 2 of the Intel redesign: the terminal's Intel page becomes the page of the
accepted mockup, with the backend that the page needs. Give the phase count at the top of your
answer, and name every open item that waits for the operator.

## 2. Rulings that bind the plan

Each is in `tasks/operator-rulings.md`; section 4 says how to read that file.

1. **The mockup is accepted and locked** (2026-10-05T06:25:32Z). The design is
   `docs/intel-redesign-mockup.html` at `5de3f268`, in the state it opens in. The plan builds that
   page. It doesn't redesign it, and a step that departs from it is listed as a departure with its
   reason.
2. **The plan doesn't write the implementation code** (same message). The implementer is
   `sonnet-implementer-high`, Sonnet 5.5 at high. So a step names the file, the symbol, and the
   behaviour the code must have; the red test by its name and the one assertion that must fail,
   with its values; and the file-scoped command with what a pass prints. No code block holds an
   implementation body or a test body. A data shape is a decision, so give it as a table of field
   names and types. A literal that is itself a decision is written exactly: a label the trader
   reads, an event key, a route, a column name.
3. **A plan ends the work** (2026-09-22). Nothing in the plan starts by itself. A worktree, an
   implementer, a plan review, and a deploy each wait for the operator's go in words.
4. **Features ship live, never in shadow mode** (2026-09-28). The plan has no shadow stage.
5. **The volume profile card is out** (2026-10-05). The backend specialist leaves the roster
   through another session's plan, `tasks/vp-go-live-2026-10-04.md`, not through this one.
6. **Intel stays in the terminal** (2026-10-04). Tower is paused and isn't planned here.

## 3. What the accepted page is

The table "What the mockup shows" in the part 2 log describes it area by area, and "Behaviour on
the mockup" lists what each control does. In short:

- A strip: INTEL, a stepper through the candle closes, a LIVE pill, the killzone chip. No tabs.
- Left, 40% of the width: BIAS. A selector for the 30m frame (the default) or the 4H frame, and one
  card. The card has GENERATE NOW, the answer (Longs only, Shorts only, or Stand aside), the
  confidence (LOW, MEDIUM, or HIGH), how long the answer has held, the summary, a bar that folds
  the reasoning (reasons for, reasons against, what would change it; open at the start), the
  byline, the disclaimer, and a bar that shows the numbered facts (closed at the start).
- Right, 60%: four specialist cards (`svi`, `liquidity`, `large_trades`, `options`) with the state,
  the vote, and one sentence, and no confidence. Then the long `cumulative_delta` card with one
  cell per timeframe. Then the candles card. Then FUSION as one line. Then "Cycles": a grid of 24
  columns at a 4H, 1H, or 30m grain, with a row per specialist, a fusion row, and two bias rows.
- A close picked in the stepper or the grid puts the whole page on that close.

All data on the mockup is sample data. Its CSS is the mockup's own; the terminal's components and
tokens are in `frontend/` and `frontend/DESIGN.md`. The five dashed notes on the page are design
notes and not part of the design. The two controls in the banner exist only on the mockup.

## 4. What to read, and how

Line numbers in any document here are hints. Anchor on the identifier.

| Order | Path | How |
|---|---|---|
| 1 | `tasks/intel-redesign-part2-2026-10-05.md` | Whole, about 300 lines. It holds the operator's requests verbatim, the design choices C1 to C12, the facts F1 to F24 with their evidence, and the questions Q1 to Q9 |
| 2 | `docs/intel-redesign-mockup.html` | 1,078 lines; read it in three calls |
| 3 | `tasks/operator-rulings.md` | Over 10,500 lines, so never whole. `Grep` for a heading, then `Read` about 75 lines from it. The three entries of 2026-10-05: "the intel redesign is carried in its own session, and it opens with a mockup"; "the operator reacts to the intel mockup, and the bias moves left and widens"; "the intel mockup is accepted, and a plan carries no implementation code" |
| 4 | `frontend/DESIGN.md` | Before any decision about the page |
| 5 | `frontend/src/features/intel/` | 25 files: the Intel page that part 1 left, the specialists page, the briefs reader |
| 6 | `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime\halfhour_chime\` | The application the bias comes from: `bias/` (`facts.py`, `candles.py`, `prompt.py`, `validate.py`, `models.py`, `service.py`, `data.py`), `biaspanel.py`, `alerts.py`. Read-only. It isn't a git repository, so cite it by file and identifier |
| 7 | `tasks/terminal-signal-removal-plan-2026-10-04.md` | Part 1's plan. Its first 120 lines show the shape of a plan on this tree, and it holds part 1's facts on the WebSocket contract and the frontend gates |
| 8 | `tasks/lessons.md`, `docs/work-inventory.md` | By `Grep` for the subject only. A work-inventory row is about 1,180 tokens, so read 10 to 15 rows per call |

Part 1 is merged into `main` at `c3786f9a` (D627). Its log is `tasks/intel-redesign-2026-10-04.md`,
which belongs to another session: read it, never edit it.

## 5. What is known, beyond the log's facts

Each of these was read on 2026-10-05 and is a pointer, not a premise. Check it before a premise
rests on it.

- The application reads the BookSmart database from the host through `docker exec psql`
  (`halfhour_chime/bias/data.py`, `CONTAINER`). So its fact sheet is built from the stored tape.
- Its `bias/candles.py` says it is a port of this repo's candle model,
  `src/booksmart/indicators/candles/model.py`. The backend has the original.
- It knows three products: `PRODUCTS` in `bias/facts.py` has ES, NQ, and GC.
- Its model call goes out over HTTP from `bias/models.py`, to its own route with its own key
  (fact F5).
- The backend already uses the words "live bias" for something else: `_periodic_live_bias_catch_up`
  in `src/booksmart/main.py` is about how fresh the specialists' votes are. The redesign's bias is
  the application's answer per frame. Pick a name in code that can't be confused with it. The label
  the trader reads is BIAS, as on the mockup.
- The hourly brief is what refreshes the specialist reads today (facts F1 and F2). The entry points
  are `generate_hourly_brief` and `_periodic_live_bias_catch_up` in `src/booksmart/main.py`.
- The live specialist rows are in `booksmart_data.staging_specialist_findings`: 252 rows in the 48
  hours to 2026-10-05T06:09:30Z, which is 12 for each of 7 specialists on each of 3 products. The
  table has a `latency_ms` column and `provider` and `model` columns, which bear on what a run
  costs. The `volume_profile` rows still arrive.
- The database read that works: `docker compose --env-file .env.prod -p booksmart exec -T
  timescaledb psql -U booksmart -d booksmart -c "..."`. Ask the catalog which schema owns a table.

## 6. Decisions the plan takes

These are yours. Pick one option for each, say what you rejected, and put the claim it rests on in
the Premises table.

1. **Where the bias is computed.** Nothing in the backend computes it (fact F5). Decide the module,
   and how it builds the fact sheet from what the backend already has in place of the
   application's port and its `docker exec` reads.
2. **The store for a bias run**, and what a row carries. The card needs the answer, the confidence,
   since when, the summary, the reasons for and against, what would change it, the facts, the
   byline, the frame, the product, and the close. A new table is a migration, which is a high-risk
   surface.
3. **How the terminal gets it**: the live update, the history that the Cycles grid and a past close
   need, and the request path of GENERATE NOW. Follow the way the terminal already gets specialist
   cycles and briefs, and say what changes in the WebSocket contract.
4. **The schedule**: a run after each 30m close and each 4H close, per product, with the
   application's settle delay or a better one. Closes are on the exchange clock from
   `products.MarketHoursSpec`, never UTC literals.
5. **One run at a time.** GENERATE NOW against a scheduled run of the same product and frame, and
   two requests at once. The mockup refuses a second run while one is in progress.
6. **A run on demand (Q9)**: whether it is stored, and how it shows. On the mockup it replaces the
   card's answer, is marked "on demand", and leaves the grid alone.
7. **The delta card at a past close.** The live moment needs no new backend field (fact F18). A
   stored specialist row doesn't hold the cells (fact F24). The accepted page shows the cells at a
   past close, so choose between storing them with each run and a stated departure. Answer the same
   question for the candles card's cells.
8. **The history each grain needs**: 24 columns is 12 hours at 30m, 24 hours at 1H, and about four
   trading days at 4H. Say where each comes from, and what the bias rows show on the day of the
   deploy, when the store is empty. No backfill of bias runs unless you can show its cost.
9. **The component map.** For each file under `frontend/src/features/intel/`: reused as it is,
   changed, or superseded. The candles card and its row are new (fact F6).
10. **The FUSION line.** It draws the backend's fused numbers; the mockup's are a stand-in (choice
    C12). Say what the dimension count shows while the backend still counts `volume_profile`.
11. **The states the mockup doesn't draw**: no bias run yet, a run that failed or was refused by
    the provider, a stale answer, a closed market, a degraded specialist, a product with no options
    read. Give each the smallest treatment that the terminal's existing patterns allow, and list
    every new word the trader would read under item 5 of section 7.

## 7. Decisions that are the operator's

Don't settle these. For each, measure what bears on it, give one recommendation with its evidence,
write the steps for the recommended option, and put the item under OPEN with the steps it holds
and what changes if the operator rules the other way.

1. **How often the specialists run (Q1)**: the hourly run of today, or a run on every 30m close.
   The cost isn't measured: model calls, run time, the cache, how fresh the options chain is.
   Measure it from stored rows and logs, not by starting a run. A change here makes the system more
   active, which is always flagged.
2. **The bias's model route and volume**: which model, through which existing route, and how many
   calls a day at the schedule of decision 4. Prefer a route and a key the backend already has. A
   new key is a write to `.env.prod`, which is the operator's, and a staged deploy.
3. **The briefs reader (Q3)**. The accepted page has no reader. Whether it leaves the terminal or
   moves to a route of its own isn't ruled. Removing it deletes implemented logic that isn't this
   session's, which is a STOP condition. The same holds for anything else decision 9 marks as
   superseded, today's specialists page first. List every such deletion by file.
4. **The prompt of the bias.** Porting the application's prompt and its validation word for word is
   a coding decision. Any change to the words the model reads is the operator's. If the prompt has
   to live under `skills/`, that is a live bind mount: say so.
5. **Every word the trader reads that isn't on the mockup**, from decision 11.

## 8. Phases

Order the phases so that the Intel page works after each one: a phase that leaves the page with an
empty half, or with less than it has today, isn't a phase. Each phase is red before green, with a
prefactor commit first where code has to move. Order them so that each item of section 7 holds as
few phases as possible, and say for each phase which items it waits for.

Name the task's worktree and its base. The plan ends with the caller's gates and the deploy steps,
each marked as needing a go.

## 9. Anti-goals

- No change to the accepted design, and no element on the page that the mockup doesn't have. That
  rules out dimension cards, a "Regime transitions" table, a DIRECTIVE or MECH row, turn
  notifications, summary chips, a confidence on a specialist card, and a volume profile card or
  row.
- The bias is shown on the terminal and nowhere else. It doesn't feed the signal path, the brief,
  the fusion, or Telegram.
- No edit under `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime`, and no dependency of the
  product on that application.
- No Python Rithmic path, no change to `BaseFeed` or `BaseOptionsFeed`, no write to `.env` from
  code.
- No change to the backend's specialist roster or to the fusion's weights.
- Nothing for Tower.

## 10. Limits on your run

- Your first command is `git rev-parse HEAD`. Put the sha on the `TOOLS` line and cite lines
  against it. The tree is shared with other sessions: never `git stash`, never `git add`, never a
  checkout.
- **The host is short of memory** (406 MB free at 06:19Z and 1,202 MB at 06:27Z on 2026-10-05, with
  the CPU at 100%). Run nothing heavy: no `pytest` run, no `npx tsc -b`, no `npx vitest run`, no
  `npx eslint`, no docker build, no headless browser, no .NET image. A `Grep`, a `Read`, a
  `git log`, and a bounded database query are fine. Give every query on a hypertable a time
  window.
- So the baseline counts aren't yours to measure. Name each file-scoped command and each caller's
  gate, and leave the counts to the dispatching session, which measures them before any
  implementer is dispatched. Say so under OPEN. A count copied from part 1's plan or log is an
  observation in another document, not a measurement.
- Never open `.env.prod` or `.env.staging` with any tool. Names only, through a redacting filter:
  `grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'`. Never run `docker compose config`.
  Print a container's environment only through the same redaction.
- `config/`, `skills/`, and `frontend/dist` are mounted live. Read them; write nothing there.
- If a step would touch a high-risk surface (a migration, the scheduler in `main.py`, a model call
  on a schedule, anything under `config/` or `skills/`), say so in Risks, with the order in which
  the image and the mounted file have to land.
