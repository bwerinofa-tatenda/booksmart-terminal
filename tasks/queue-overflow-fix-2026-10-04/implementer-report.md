# Implementer report: the batch feed consumer, steps 1 to 3

Written out by the dispatching session on 2026-10-04 from the text the implementer returned. The
implementer (`sonnet-implementer-high`, Sonnet 5.5 at high) could not write its own report file: the
harness refused the `Write` ("Subagents should return findings as text, not write report files"), so
`REPORT-queue-batch.md` never existed in the worktree. The body below is the returned text, unedited
apart from this header and the case of its last heading.

The shas in the body are on branch `queue-batch-consumer` in the worktree
`C:\Users\Tatenda Bwerinofa\Projects\bs-queue-batch`. On `main` the same three changes are cherry-picks:

| step | worktree sha | sha on `main` |
|---|---|---|
| 1 prefactor | `c7b9da8d` | `53ad7a9e` |
| 2 red | `ebe73aab` | `848bf31d` |
| 3 green | `f02e192f` | `d72b0042` |

`git diff f02e192f d72b0042 --stat -- src tests tasks/queue-overflow-fix-2026-10-04/turns_probe.py`
prints nothing, so the code on `main` equals the branch tip.

---

# Report: queue-batch consumer, steps 1 to 3 (done)

STATUS: all three steps done; all twelve mutants killed by their named tests; tree clean.
LAST UPDATED: 2026-10-04T09:19:20Z (pasted)
NEXT (caller): C5 gates (full suite, ruff over src/scripts/tests, vale_changed), the review per D-10, the Dnnn, then the deploy on the operator's go.

## Commits (branch queue-batch-consumer, base 6ee0b524)

| step | sha | subject |
|---|---|---|
| 1 prefactor | c7b9da8d1baa7e8fad324ba693a120955d3cb473 | refactor(feed): move the idle-tick stream to a module |
| 2 red | ebe73aabd47a9b0484283920812ad6dbda2b94f0 | test(feed): pin the consumer stream's turn cost |
| 3 green | f02e192f3d78fd7f982a114e6b1306a468ce1a7d | fix(feed): hand queued events over in batches |

## Shell check

- Bash `git rev-parse HEAD` returned empty. PowerShell printed `6ee0b524c9e3d3e542022d1a97bdbe541b665c9c`, branch `queue-batch-consumer`.
- `booksmart.__file__` resolves under `bs-queue-batch\src\booksmart`.

## Step 1 verification (last lines)

- `git grep -n stream_with_idle_ticks -- src/booksmart/main.py`: 3 lines (import at 6579, `async for event in stream_with_idle_ticks(feed):` at 6643, comment at 6645). No `async def` line.
- ruff main.py + idle_ticks.py: `All checks passed!`
- six-file command: `130 passed in 1.41s`
- tests/feeds: `207 passed in 10.23s`
- `git status --porcelain`: ` M src/booksmart/main.py`, `?? src/booksmart/feeds/idle_ticks.py`, plus the brief.

## Step 2 verification

- `4 failed, 7 passed in 0.78s`. The four match the plan's table, with the first failure line of each:
  - `test_of_1024_events_costs_the_loop_at_most_16_turns`: `AssertionError: consuming 1,024 already-queued events took 3072 event-loop turns (3.000 per event); the budget is 16`
  - `test_an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn`: `AssertionError: an event queued on a quiet feed reached the consumer after 3 event-loop turns; the budget is 1`
  - `test_hands_the_loop_back_once_a_batch_has_run_10_ms`: `AttributeError: 'NatsFeed' object has no attribute 'stream_batched'`
  - `test_does_not_add_a_turn_for_a_consumer_that_yields_on_every_event`: `AttributeError: 'NatsFeed' object has no attribute 'stream_batched'`
- Probe (Python 3.12.10):
  - `backlog 1024: turns=3072 per_event=3.0000 in_order=True`
  - `backlog 5000: turns=15000 per_event=3.0000 in_order=True`
  - `quiet feed: turns from arrival to delivery, worst of 50 = 3`
- ruff on the test file and the probe: `All checks passed!`

## Step 3 verification

- `tests/feeds/test_idle_ticks.py`: `11 passed in 0.39s`
- Probe: `backlog 1024: turns=3 per_event=0.0029 in_order=True`, `backlog 5000: turns=20 per_event=0.0040 in_order=True`, `quiet feed: ... worst of 50 = 1` (see OPEN 1).
- tests/feeds: `218 passed in 9.87s`
- six-file command: `130 passed in 1.13s`
- ruff over `src/booksmart/feeds`, `main.py` and the test file: `All checks passed!`

## Step 3e: mutants

All twelve killed by the test the plan names, and the tree was clean after each revert (`git status --porcelain -- src tests` empty). Each row's pytest line is the last line of that run.

| # | last pytest line | tests that failed | named test among them |
|---|---|---|---|
| M1 | 2 failed, 9 passed in 0.61s | never_runs_past_256_events_without_a_loop_turn; hands_the_loop_back_once_a_batch_has_run_10_ms | yes |
| M2 | 1 failed, 10 passed in 0.77s | never_runs_past_256_events_without_a_loop_turn | yes |
| M3 | 1 failed, 10 passed in 0.88s | hands_the_loop_back_once_a_batch_has_run_10_ms | yes |
| M4 | 4 failed, 7 passed in 0.75s | arrives_whole_and_in_order; an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn; a_silent_feed_yields_idle_ticks_and_then_the_late_event; idle_ticks_resume_after_a_backlog_and_nothing_is_repeated | yes |
| M5 | 2 failed, 9 passed in 0.75s | of_1024_events_costs_the_loop_at_most_16_turns; an_event_on_a_quiet_feed_reaches_the_consumer_on_the_next_turn | yes |
| M6 | 2 failed, 9 passed in 10.98s | a_silent_feed_yields_idle_ticks_and_then_the_late_event; idle_ticks_resume_after_a_backlog_and_nothing_is_repeated | yes |
| M7 | 1 failed, 10 passed in 5.88s | stops_at_a_disconnect_and_leaves_the_rest_queued | yes |
| M8 | 1 failed, 10 passed in 0.71s | a_replay_feed_runs_through_the_same_stream | yes |
| M9 | 1 failed, 10 passed in 0.63s | defaults_to_one_second | yes |
| M10 | 1 failed, 10 passed in 0.59s | hands_the_loop_back_once_a_batch_has_run_10_ms | yes |
| M11 | 1 failed, 10 passed in 0.67s | does_not_add_a_turn_for_a_consumer_that_yields_on_every_event | yes |
| M12 | 1 failed, 10 passed in 3.73s | a_silent_feed_yields_idle_ticks_and_then_the_late_event | yes |

After the last revert:

- `(git status --porcelain -- src tests | Measure-Object).Count` printed `0`.
- `git log --oneline -3`: `f02e192f fix(feed): hand queued events over in batches`, `ebe73aab test(feed): pin the consumer stream's turn cost`, `c7b9da8d refactor(feed): move the idle-tick stream to a module`.
- Final run: `11 passed in 1.02s`.
- C4 count (`git diff 6ee0b524..HEAD --stat` over base.py, services/, heatmap, recorder, monitoring, core, as a count): `0`.
- `git status --porcelain` shows only `?? BRIEF-queue-batch.md`.

## Open items

1. **Probe 5000-event figure.** The host prints `turns=20 per_event=0.0040` or `turns=19 per_event=0.0038`, varying run to run (five reruns gave 20, 20, 19, 19, 20). The plan says 19. The 1024 and quiet-feed figures matched every time. I read the variation as the 10 ms time bound, because a longer batch ends early on a slower run. It isn't a count in the brief's stop list, so I carried on. C3 checks `turns=3` for 1024 and `worst of 50 = 1`, so it isn't affected.
2. **No report file on disk.** My Write of `REPORT-queue-batch.md` was refused by the harness ("Subagents should return findings as text, not write report files"). I did not work around it, so this message is the whole report and `REPORT-queue-batch.md` doesn't exist in the worktree.
3. **Commit-message footer.** The attribution reminder asks for a `Co-Authored-By` footer. I tried it once and `scripts/hooks/commit-msg` refused it with "no AI attribution footer", which agrees with the user's global rule. All three commits use the plan's exact commit commands, with no footer and no `--no-verify`.
4. **Mutants driven by a script.** The twelve mutants were applied by `run_mutants.py` in the session scratchpad, not by hand. It asserts that each find text occurs once, inside `stream_batched` where the plan says so, and it reverts with the plan's `git checkout --` command. `nats_feed.py` is CRLF and `idle_ticks.py` is LF, and the script respects both.
5. **Read outside the worktree.** One read-only .NET `ReadAllBytes` call with relative paths resolved against the live tree (`booksmart-terminal`) and reported the CRLF count of its `nats_feed.py`. I redid it with absolute worktree paths. Nothing was written under the live tree.
