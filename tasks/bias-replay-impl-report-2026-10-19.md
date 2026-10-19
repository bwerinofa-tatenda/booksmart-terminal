# Bias replay implementation report (2026-10-19)

**STATUS:** done, both commits in the worktree, nothing launched, no API call made
**LAST UPDATED:** 2026-10-19 (after the green commit)

**DONE:**
- Worktree fast-forwarded from a9d5b72c to 54f5f293 (the brief's commit; a9d5b72c was an ancestor, clean tree).
- `a6cd0a27` test(bias): pin the replay guards and the mark list (red)
- `0df96dd3` feat(bias): replay the 30m bias on past marks (green)

**NEXT:** the dispatching session cherry-picks both commits, copies `src/` and the script into the
`booksmart` container, runs `--dry-run` once, then launches (command below).

**OPEN:**
- The worktree started at a9d5b72c, 29 commits behind the commit the brief names, so the brief was
  not on disk. I ran `git merge --ff-only 54f5f293` in the worktree, then read the brief.
- Date stripping removes ISO dates, full and 3-letter weekday and month names (a parenthesis around a
  name goes with it). "May" is left alone because it is also a word. I read `facts.py` for every
  date-bearing format: the only calendar date in a rendered sheet is the head line
  (`facts.py:77`, `as_of_ny` is `%Y-%m-%d %H:%M` from `loader.py:53`); every other time in the
  sheet is `ny[11:]` or `HH:MM`. Calendar event names (`facts.py:875`) come from the news store
  and could hold a month; the pattern covers that, except "May". I couldn't render a real sheet
  here (no database), so `--dry-run` is where to check one sheet for leaks.
- Budget arithmetic: `may_start` holds back 0.02 USD per concurrency slot, as the brief says. A run
  costs about 0.003 to 0.005 USD by the token probe, so 17 USD covers roughly 3,500 to 5,500 of the
  8,521 marks the list holds (counted at 2026-10-19 20:45Z: GC 2,943, ES 2,789, NQ 2,789). Newest
  sessions go first, so the cap will cut the oldest sessions. This is an estimate, not measured.
- `scripts/bias_replay.py` imports the private `_model_id` and `_stored_facts` from
  `outlook/service.py` so the output has the stored shape; a rename there breaks it.

## Red run (a6cd0a27)

`PYTHONPATH=src python -m pytest tests/scripts/test_bias_replay.py -q`

```
FAILED tests/scripts/test_bias_replay.py::test_is_peak_follows_the_go_peak_hours[when0-False] ... [when9-False]
FAILED ...::test_cost_counts_cached_tokens_at_the_cached_rate
FAILED ...::test_cost_of_an_unlisted_model_uses_the_qwen_rates
FAILED ...::test_strip_dates_keeps_the_time_of_the_head_line
FAILED ...::test_strip_dates_removes_every_iso_date_and_weekday_or_month_name
FAILED ...::test_marks_start_with_the_newest_session_and_never_pass_the_start_time
FAILED ...::test_marks_within_a_session_run_oldest_first_with_products_interleaved
FAILED ...::test_marks_apply_the_skip_list_per_product
FAILED ...::test_marks_hold_only_marks_the_market_traded
FAILED ...::test_resume_reads_done_keys_and_spend_whatever_the_status
FAILED ...::test_resume_of_a_missing_file_is_empty
FAILED ...::test_budget_check_refuses_a_start_that_could_pass_the_cap
21 failed in 0.75s
```
Every failure is the stub's `NotImplementedError`.

## Green run (0df96dd3)

```
PYTHONPATH=src python -m pytest tests/scripts/test_bias_replay.py -q   ->  21 passed
python -m ruff check --no-cache scripts/bias_replay.py tests/scripts/test_bias_replay.py   ->  All checks passed!
```
The full suite was not run (the caller's gate). `--help` parses. A scratch check (not committed) fed
`models.ask` through the usage wrapper with a faked `urlopen`: usage was captured from inside
`asyncio.to_thread` (8 records over the retry and fallback chain, cost 0.0041 USD) and the product's
retry and fallback logic ran unchanged.

## Mutation pinning (18 mutants, scratch harness, each reverted and the file confirmed byte-identical)

| Mutant | Killed by |
|---|---|
| peak `1 <= h` to `1 < h` | `test_is_peak_follows_the_go_peak_hours[when1-True]` |
| peak weekday `< 5` to `< 6` | `test_is_peak_follows_the_go_peak_hours[when8-False]` |
| peak `h < 10` to `h <= 10` | `test_is_peak_follows_the_go_peak_hours[when7-False]` |
| budget cap lowered | `test_budget_check_refuses_a_start_that_could_pass_the_cap` |
| budget ignores concurrency | `test_budget_check_refuses_a_start_that_could_pass_the_cap` |
| cached tokens billed as uncached | `test_cost_counts_cached_tokens_at_the_cached_rate` |
| unlisted model not at qwen rates | `test_cost_of_an_unlisted_model_uses_the_qwen_rates` |
| ES/NQ skip dates dropped | `test_marks_apply_the_skip_list_per_product` |
| all-product skip dates dropped | `test_marks_apply_the_skip_list_per_product` |
| marks past the start time | first run SURVIVED: the assertion read `marks[-1]`, the oldest session's last mark. Fixed to `max(...)`; killed by `test_marks_start_with_the_newest_session_and_never_pass_the_start_time` |
| oldest session first | `test_marks_start_with_the_newest_session_and_never_pass_the_start_time` |
| products not interleaved | `test_marks_within_a_session_run_oldest_first_with_products_interleaved` |
| session date without the +6 h | `test_marks_start_with_the_newest_session_and_never_pass_the_start_time` |
| resume keeps only answered rows | `test_resume_reads_done_keys_and_spend_whatever_the_status` |
| resume drops the spend | `test_resume_reads_done_keys_and_spend_whatever_the_status` |
| ISO date not stripped | `test_strip_dates_keeps_the_time_of_the_head_line` |
| names not stripped | `test_strip_dates_removes_every_iso_date_and_weekday_or_month_name` |
| closed-market marks kept | `test_marks_start_with_the_newest_session_and_never_pass_the_start_time` |

No survivor after the one fix. Not pinned by a test: `run_one`, the usage wrapper's request
(copied from `models._chat`), the worker loop and the progress line; they need the database and the
network, so they are the dry run's and the first minutes of the live run's to show.

## How main.py's construction was reproduced

| Piece | main.py | bias_replay.py |
|---|---|---|
| settings | `main.py:2368` `load_config()` | `_connect`, `load_config()` |
| Postgres engine, readiness | `main.py:2465,2469` `init_postgres`, `wait_for_postgres` | `_connect`, same calls; exits if not ready |
| `booksmart_data` store (`bd_ready()` for `_events`) | `main.py:2485` `init_booksmart_data(settings.database_url)` | `_connect`, same call; exits if `bd_ready()` is false |
| `get_pg_session` | `main.py:2492` | `_connect` |
| `bar_repo` | `main.py:2720` `BarRepository(session_factory=get_pg_session)` | `_connect` |
| market hours | `main.py:2399` `product_spec.market_hours` | `get_product(root).market_hours` |
| the run | `outlook/service.py:152-201` `_once` | `run_one`: `load_inputs`, `build`, `render`, `strip_dates`, `models.ask(..., **sheet.checks)` |

`save_run` is never imported or called, and no event bus is built.

## Launch

From the main tree, PowerShell (container paths are mangled by Git Bash). Copy first:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart sh -c "rm -rf /tmp/replay && mkdir -p /tmp/replay/scripts"
docker compose --env-file .env.prod -p booksmart cp src booksmart:/tmp/replay/src
docker compose --env-file .env.prod -p booksmart cp scripts/bias_replay.py booksmart:/tmp/replay/scripts/bias_replay.py
```

Dry run (prints one stripped sheet per product, writes nothing, no API call):

```powershell
docker compose --env-file .env.prod -p booksmart exec -T -e PYTHONPATH=/tmp/replay/src booksmart python /tmp/replay/scripts/bias_replay.py --dry-run
```

Launch (detached; the log is the progress line and the stop reason):

```powershell
docker compose --env-file .env.prod -p booksmart exec -T -d -e PYTHONPATH=/tmp/replay/src booksmart sh -c "mkdir -p /app/data/research && python /tmp/replay/scripts/bias_replay.py --budget-usd 17 --concurrency 4 --output /app/data/research/bias_replay_2026-10-19.jsonl >> /app/data/research/bias_replay_2026-10-19.log 2>&1"
```

Check it runs: `docker compose --env-file .env.prod -p booksmart exec -T booksmart sh -c "tail -n 3 /app/data/research/bias_replay_2026-10-19.log; wc -l /app/data/research/bias_replay_2026-10-19.jsonl"`.
A resume is the same launch line again; it skips every (product, mark) already in the file and
counts the file's `cost_usd` toward the 17 USD. The script exits 0 on peak hours (01:00 UTC on a
weekday), on the budget, or when no mark is left.
