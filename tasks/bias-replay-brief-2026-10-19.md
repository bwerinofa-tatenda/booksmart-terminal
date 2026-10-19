# Brief: replay the 30m bias on the mark, under a $17 cap (2026-10-19)

Parent plan: `tasks/bias-backtest-2026-10-19.md` (read its OPEN section for the measurements).
Operator go in words, 2026-10-19: "yes go ahead, start it in tonight's off-peak window".
Urgent: the off-peak window closes at 01:00 UTC. Keep the script small.

## What to build

`scripts/bias_replay.py` and `tests/scripts/test_bias_replay.py`. The script regenerates the
30m bias for past marks with the code in `main` (the boundary-exact cadence of `c93410df`, not
yet deployed) and appends one JSON line per run to a file. It never writes the database, never
calls `outlook.store.save_run`, never publishes on the event bus.

It runs inside the `booksmart` container (that is where `OPENCODE_API_KEY` and the database
settings live), with this tree's `src/` copied to `/tmp/replay/src` and put first on
`PYTHONPATH`. The dispatching session does the copy and the launch; you don't.

## Behaviour

1. **Marks.** Products GC, ES, NQ. For each, every 30m mark that
   `booksmart.outlook.schedule.is_scheduled_mark("30m", mark, market_hours)` accepts, using the
   product's `MarketHoursSpec` (see how `main.py` resolves `active_market_hours` per product).
   Sessions from 2026-10-19 back to 2026-07-20, **newest session first**; within a session,
   oldest mark first, products interleaved. Skip session dates 2026-09-07 and 2026-09-08 for all
   three, and 2026-09-17 and 2026-09-18 for ES and NQ (session date = New York date of
   `mark + 6 h`). Only marks at or before the time the script starts.
2. **One run** = the live path in `outlook/service.py:_once` with `as_of = mark`:
   `load_inputs(root=..., as_of=mark, frame="30m", bar_repo=..., pg_session_factory=get_pg_session,
   market_hours=...)`, then `facts.build(root, inputs, "30m")`, `sheet.render()`, then
   `models.ask(sheet.product, text, sheet.ids(), "30m", **sheet.checks)`. Build `bar_repo`,
   `get_pg_session` and the `booksmart_data` store the way `main.py` does (grep `bar_repo =` and
   the `bd_` init calls); `_events` needs `bd_ready()`.
   `OutlookUnavailable` gives status `unavailable` (no API call); any other exception gives
   `failed` with the message; an answer of `None` gives `no_answer`.
3. **No calendar date reaches the model.** Remove the `YYYY-MM-DD` date from the rendered text
   before `ask` (the head line reads "... as of 2026-10-19 16:29 New York time"; keep the time).
   Check one rendered sheet for any other date, month name or weekday and strip those the same
   way. Pass the stripped text to `ask`, and pass the same text's fact ids.
4. **Usage capture without changing `models.py`.** Monkeypatch `booksmart.outlook.models._chat`
   with a wrapper that makes the same request, records `usage` (model id, `prompt_tokens`,
   `prompt_tokens_details.cached_tokens`, `completion_tokens`) for that run, and returns the
   content exactly as the original does, raising the same `ModelError` / `EmptyAnswer` cases. The
   retry and fallback logic of `ask` stays the product's.
5. **Cost.** USD per 1M tokens, Go plan, off-peak (fetched 2026-10-19 from opencode.ai/docs/go):
   `deepseek-v4.1-flash` 0.15 input, 0.60 output, 0.003 cached; `qwen3.7-plus` 0.40, 1.60, 0.04;
   `glm-5.3-flash` 0.15, 0.50, 0.03; `mimo-v2.6-flash` 0.14, 0.28, 0.0028. Uncached input =
   prompt − cached. A model id not in the table costs at the qwen rates.
6. **Budget guard.** `--budget-usd` default 17. Spent = the sum of `cost_usd` over the output file
   (so a resume counts earlier spend) plus this process's runs. Don't start a run when
   spent + 0.02 × concurrency > budget. Stop when nothing more may start and in-flight runs end.
7. **Peak guard.** Don't start a run when UTC now is Monday to Friday and the hour is in
   [01:00, 04:00) or [06:00, 10:00). On entering peak, let in-flight runs finish and exit 0 with a
   line saying it stopped for peak. A resume continues where it stopped.
8. **Resume.** On start, read the output file and skip every (instrument, mark) already in it,
   whatever its status.
9. **Concurrency.** `--concurrency` default 4: an `asyncio.Semaphore`, `ask` in
   `asyncio.to_thread` as the service does. Append each line as soon as its run ends, flushed.
10. **Output line** (JSON): `instrument`, `contract`, `close_at` (the mark, UTC ISO),
    `as_of` (same), `generated_at` (mark + 120 s: the operator's "known at 08:32" model),
    `trigger` ("replay"), `status`, `permission`, `confidence`, `model` (id), `attempts`,
    `usage` (list per call), `cost_usd`, `facts` (same shape as `service._stored_facts`, with the
    stripped head), `answer`, `error`. Default path
    `/app/data/research/bias_replay_2026-10-19.jsonl` (create the directory).
11. **Progress.** Every 25 runs, one log line: runs done, by status, spent USD, runs per hour,
    the session being worked.
12. `--dry-run`: build and print one stripped sheet per product for the newest mark, make no
    API call, write nothing.

## Tests (small, no database, no network)

Pure helpers, asserted through their return values: the peak predicate at boundaries (00:59
off, 01:00 on, 04:00 off, 06:00 on, 10:00 off, Saturday 02:00 off); the cost of a usage record
with cached tokens; date stripping on a real-shaped head line; the mark list (newest session
first, skip list applied, nothing after the start time); the resume skip set from a file; the
budget check refusing a start at the edge.

Verification: `PYTHONPATH=src python -m pytest tests/scripts/test_bias_replay.py -q` and
`python -m ruff check --no-cache scripts/bias_replay.py tests/scripts/test_bias_replay.py`.

## Hand-back

Commit path-scoped in your worktree. Report to `tasks/bias-replay-impl-report-2026-10-19.md`:
the commits, the test output, how `main.py`'s construction was reproduced (file:line), and the
exact `docker compose exec` command line to launch it (with `PYTHONPATH=/tmp/replay/src`).
