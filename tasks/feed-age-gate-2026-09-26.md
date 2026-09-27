# Feed-age emission gate (priority row 3), plan

STATUS: implemented and verified on branch `feed-age` (priority row 3), not yet in `main`. Waiting for the batch 2 integration branch, the review (D14), and the operator's go in words for the deploy
LAST UPDATED: 2026-09-27T06:26:48Z, after the session's checks and D605. Before that, 05:58:42Z at the dispatch, and 05:55:19Z at the freeze, after O1 to O3 ran. Before that, 2026-09-26T20:31:36Z, all sections written: CONTRACT, Premises, Decisions, Steps with the mutation table, Risks and escalation, Open items, Working notes; `vale_changed.py` 0 alerts
TOOLS: Bash answered `git rev-parse HEAD` with dc5db1eb569e35eec7ec096cf24657e9c2b9aba3 at 2026-09-26T20:02:15Z, and with ed356e52695f001fb49f7d56448eb5487185e045 at 2026-09-26T20:16:52Z (no `src`, `tests` or `services` change between the two)
DONE: Steps 1 to 4 on branch `feed-age` in the worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-feed-age`, on top of `ac251446`: live loop red `8fac19bf`, green `cc5db4ec`; episode path red `bc467b8d`, green `ec64d21c`. "After the implementer" items 2 to 6, all 2026-09-27: each red checked out alone fails as Steps names (`11 failed`, and `3 failed, 11 passed`, counted per test case from JUnit XML); the neighbours report `40`, `42` and `48 passed`; 20 of 20 mutants in the table are killed by the tests named against them; the full suite at `ec64d21c` reports `8595 passed, 1 skipped, 26 deselected`, exit 0 (the base's 8581 plus the 14 new), with the worktree's own `src` on the import path; `ruff check --no-cache` is clean; the diff check names only the four files. D605 is recorded in `docs/work-inventory.md` at `0f3af707`. O1 to O3 are measured (P44 to P47). The worktree's untracked brief and message files are removed
NEXT: merge `feed-age` into the batch 2 integration branch with rows 4 to 6 (and P3 if IN), then item 7: the review (D14) by `opus-code-reviewer`, scoped to the four files and their direct callers, with its report written to a tracked file under `docs/`. The rebuild and deploy wait for the operator's go in words
DECIDED: D1 to D17 in Decisions. In short: hold when `bridge.feed_age_seconds` > 60 s (the operator went with the dispatching session's recommendation on 2026-09-25, D298 attribution); read `get_status()` at the check; unmeasured holds, an absent key (synthetic, replay) passes; the live-loop hold goes after the tick gate and before the bias read; both emission paths, the episode path as a separable phase 2; one predicate module; no bridge change, no template key, ships in the image; review needed. Added 2026-09-27, all mine: (a) D14's need check: a review IS needed, scoped to the four files in the CONTRACT's diff check and their direct callers. It runs on the batch 2 integration branch before main takes the code, so one review covers rows 3 to 6 (reviews at critical points, 2026-09-23). (b) The CONTRACT's base moved from `dc5db1eb` to `f297eb8a` before the freeze, because rows 1, 2 and 7 merged into main in between. Its counts were re-measured there (P41, P42), and the diff check now excludes `docs/` and `tasks/`, where this session and the peer sessions write, instead of naming this plan and `docs/work-inventory.md`. (c) The implementer is Space Bunny on opencode Zen at max effort (operator, 2026-09-27). Its command cap is 120 s, not Cline's 30 s, so the brief overrides the Steps' 30 s wording; D16's split stands. (d) The session writes the four commit messages into untracked files `fa-msg-s1.txt` to `fa-msg-s4.txt`, copied from Steps, in place of the implementer writing `feed-age-commit-msg.txt`. (e) Phase 2 ships. The go doesn't name the live loop only, so D7 stands, and O1 now prices it: 29 of 100 September episode emissions would have been held, all while the bridge feed was 61 s to 9,560 s late (P44, P45). It stays separable until the deploy: if the operator names the live loop only, the batch reverts Steps 3 and 4's commits. (f) The red checks count failures per test case from `--junitxml`, because with `--tb=line` pytest prints each failure message twice, so a count of text occurrences reads double
OPEN: none. O1 to O3 are measured (P44 to P47), and O2 needs no second read

## CONTRACT

**FROZEN:** 2026-09-27

Deliverables:

1. A new module `src/booksmart/signals/feed_age_gate.py` holding `BRIDGE_FEED_AGE_LIMIT_SECONDS = 60.0` and `bridge_feed_age_hold(feed) -> str | None`, which reads `feed.get_status()["bridge.feed_age_seconds"]` and returns `"age=<n>s limit=60s"` over the limit, `"age=unmeasured limit=60s"` when the key is present with `None`, and `None` within the limit or when the key is absent.
2. The specialist live loop holds a slot on that predicate before it reads the bias or generates anything, through a new `_record_bridge_feed_age_skip` in `src/booksmart/main.py`. A held slot writes one `signal_attempts` row (reason `BRIDGE_FEED_STALE`, outcome `SKIPPED`, `error_message` the predicate's string) and one WARNING log line carrying `reason=bridge_feed_stale`.
3. The episode emission path holds an armed emission on the same predicate before it counts, stores or sends: `EpisodeEmissionService` gains a `feed_age_hold` callable, `main.py` passes `lambda: bridge_feed_age_hold(feed)`, and a held emission logs `episodes.emission_held_feed_stale` with its reason and writes no `signals` row.
4. Tests for 1 to 3, committed red before green, and the mutation table in Steps run by the dispatching session.
5. A `Dnnn` row in `docs/work-inventory.md` for the behaviour change, written by the dispatching session (the implementer does not append to that shared table).

Done when (each check is yes or no):

- `python -m pytest -o "pythonpath=src ." tests/signals/test_feed_age_gate.py -q -p no:cacheprovider` reports `14 passed`.
- The same command on `tests/test_specialist_live_runtime.py`, `tests/signals/test_episode_emission.py` and `tests/episodes/test_ledger_config.py` reports `40 passed`, `42 passed` and `48 passed` (all three as measured at the base, `f297eb8a`, and unchanged from `dc5db1eb`).
- Each red commit, checked out alone, fails exactly the tests Steps names for it, with the error Steps names.
- Every mutant in the Steps mutation table is killed by the test named against it.
- `PYTHONPATH=src python -m pytest tests -q` shows no failure, as the base's tree showed none (`8581 passed, 1 skipped, 26 deselected`), and `python -m ruff check --no-cache src scripts tests` is clean.
- `git diff f297eb8a --stat -- . ":(exclude)docs" ":(exclude)tasks"` after the four commits names only `src/booksmart/signals/feed_age_gate.py`, `src/booksmart/main.py`, `src/booksmart/signals/episode_emission.py` and `tests/signals/test_feed_age_gate.py`. Every test lives in the one new test file, so this diff shares no file with row 1's (`tasks/ledger-filing-2026-09-26.md`, CONTRACT check 8).

Anti-goals:

- No change to `BaseFeed`, `BaseOptionsFeed`, `NatsFeed` or the C# bridge.
- No change under `config/`, `skills/`, `alembic/`, `frontend/` or the compose files, and no new env var or template key.
- No change to `_record_stale_feed_skip`, `FEED_STALE_THRESHOLD_SECONDS`, the monitoring rules on `bridge.feed_age_seconds`, or the shadow loop.
- No second threshold, no grace window, no break-reopen exemption, no configurability of the 60 s.
- No retry or re-queue of a held slot or a held emission.
- No hold placed after `orchestrator.generate_signal` returns.

## Premises

| claim | label | evidence | when |
|---|---|---|---|
| P1. The shipped live-loop gate reads the Python-side tick age, at 120 s | mechanism | `src/booksmart/main.py:5805-5815` calls `_record_stale_feed_skip(... threshold_seconds=FEED_STALE_THRESHOLD_SECONDS)`; `monitoring/service.py:68` `FEED_STALE_THRESHOLD_SECONDS = 120` | 2026-09-26 |
| P2. The Python-side tick age is time since the last ACCEPTED tick, so late ticks that keep arriving read near zero | mechanism | `feeds/nats_feed.py:918-922` `return time.monotonic() - self._last_tick_time` | 2026-09-26 |
| P3. `bridge.feed_age_seconds` is computed at the moment `get_status()` is called, from the stored `last_trade_ssboe` and the wall clock | mechanism | `nats_feed.py:630-632`; `:282` `max(0.0, datetime.now(timezone.utc).timestamp() - stamp)` | 2026-09-26 |
| P4. It is `None` when the stamp is absent, unreadable or `<= 0` | mechanism | `nats_feed.py:275-280` | 2026-09-26 |
| P5. It is `None` before the first status message of the process | mechanism | `nats_feed.py:335` `_last_status = None`; `:600` `bridge_status = self._last_status or {}` | 2026-09-26 |
| P6. The status message arrives on its own NATS subscription callback, not through the tick queue | mechanism | `nats_feed.py:408` `subscribe("rithmic.status", cb=self._on_status_message)`; `:1066-1071` | 2026-09-26 |
| P7. The bridge publishes `rithmic.status` every 5 s | mechanism | `services/rithmic-bridge/src/Nats/NatsPublisher.cs:380` `Task.Delay(TimeSpan.FromSeconds(5), ct)`, `:389-390` publish | 2026-09-26 |
| P8. The stamp is a whole epoch second | mechanism | `services/rithmic-bridge/src/Metrics/BridgeMetrics.cs:130` `public long LastTradeSsboe` | 2026-09-26 |
| P9. If status messages stop, the reading climbs with the wall clock, so a stale copy of the value reads as late, not as fresh | mechanism | follows from P3: the stored stamp stays and `now` advances (`nats_feed.py:282`) | 2026-09-26 |
| P10. With status flowing, the reading over-states the true last-trade age by at most about 6 s (one 5 s interval plus the 1 s stamp truncation) | mechanism | P3, P7, P8 | 2026-09-26 |
| P11. The stamp is overwritten by every non-option trade on the bridge, whatever the symbol, so the reading is bridge-wide | mechanism | `NatsPublisher.cs:149-160` `_metrics.LastTradeSsboe = tick.Ssboe` in the non-option branch | 2026-09-26 |
| P12. The bridge carries one main Rithmic connection | mechanism | `BridgeMetrics.cs:141-142` `CurrentGateway`, "Gateway the main connection is currently using" | 2026-09-26 |
| P13. The stamp is set when the tick is queued for NATS, so a backlog in the bridge's own outbound queue after that point would read fresh | mechanism | `NatsPublisher.cs:149-151` `EnqueueTick(...)` then the stamp at `:159` | 2026-09-26 |
| P14. Synthetic and replay feeds report no `bridge.feed_age_seconds` key | mechanism | `feeds/simulator/synthetic_feed.py:155-166`; `feeds/simulator/replay_feed.py:158-173` | 2026-09-26 |
| P15. Every feed has `get_status()` | mechanism | `feeds/base.py:60-63`, abstract on `BaseFeed` | 2026-09-26 |
| P16. The process's `feed` is one of `SyntheticFeed`, `ReplayFeed` or `NatsFeed`, bound before the emission service is built | mechanism | `main.py:2391`, `:2396`, `:2412`; `EpisodeEmissionService` built at `:3552`; `:3565` already passes `feed=feed` | 2026-09-26 |
| P17. There are two live emission paths to the signals thread: the specialist live loop and the episode emission service | mechanism | `main.py:5859-5900` -> `:870-922` `bot.broadcast_signal`; `main.py:3552-3556` `fan_out(("telegram", bot.broadcast_signal), ...)` and `signals/episode_emission.py:275-336` | 2026-09-26 |
| P18. The episode emission path is switched on for all three products in the templates on disk | mechanism | `config/templates/gc-default.yaml:153`, `es-draft.yaml:185`, `nq-draft.yaml:193`, each `emission_enabled: true` | 2026-09-26 |
| P19. `generate_signal` changes state before it returns a signal (invalidates opposing signals, stores `_active_signals`, publishes `SignalGenerated`, records an `EMITTED` attempt, sets the cooldown) | mechanism | `ai/orchestrator.py:1802-1868` | 2026-09-26 |
| P20. The live loop's skip recorder writes a `signal_attempts` row with the reason in `error_class` and `macro_brief_failure_reason` | mechanism | `main.py:925-978` | 2026-09-26 |
| P21. The skip reason is free text with no enum or constraint behind it | measured | Grep `FEED_STALE\|NO_CURRENT_SPECIALIST_BIAS\|SPECIALIST_LIVE_SLOT_UNSERVED` over `src/**`, `alembic/**`, `scripts/**`, `frontend/src/**`: hits only at `main.py:519, 574, 674, 5765, 5809, 5828` and `monitoring/service.py:68, 241` | 2026-09-26 |
| P22. The episode budget is counted from stored rows, so an emission held before the store spends no budget | mechanism | `signals/episode_emission.py:285-298` `count_signals_for_session(...)` then `save_signal` | 2026-09-26 |
| P23. `main.py` constructs `EpisodeEmissionService` at exactly one site | mechanism | `tests/episodes/test_ledger_config.py:545-552` asserts one construction; `main.py:3552` | 2026-09-26 |
| P24. No test runs `specialist_live_signal_loop`; tests only parse it | measured | Grep `specialist_live_signal_loop\|EpisodeEmissionService\(` over `tests`: `tests/test_specialist_live_runtime.py` (AST), `tests/ai/test_armed_setup.py:11` (docstring only), `tests/signals/test_episode_emission.py` | 2026-09-26 |
| P25. `main.py` logs through stdlib `logging` under the module name; `episode_emission.py` through `structlog` | mechanism | `main.py:6`, `:20`; `episode_emission.py:16`, `:31` | 2026-09-26 |
| P26. A product whose ticks stop is already held by the shipped gate at 120 s | mechanism | `main.py:646-661` (declines when `last_tick_age_seconds()` exceeds the threshold) | 2026-09-26 |
| P27. At the reopen after the daily break, a brief generated before the open is not current, so the slot at the boundary skips on the bias check today | mechanism | `main.py:590-600` (`if generated_utc < session_open: return False`) | 2026-09-26 |
| P28. GC has no 16:15 to 16:30 ET break, while ES and NQ do | mechanism | `products/gc.py:55-63` (no `extra_breaks`); `products/es.py:77`, `products/nq.py:75` | 2026-09-26 |
| P29. The warning rule on the same metric uses 60 s, sustained 120 s, under D485 | mechanism | `monitoring/service.py:219-234` | 2026-09-26 |
| P30. Test-file wall times and passing counts at `dc5db1eb`: `tests/test_specialist_live_runtime.py` 40 in 7.7 s; `tests/signals/test_episode_emission.py` 42 in 5.3 s; `tests/episodes/test_ledger_config.py` 48 in 3.6 s; `tests/integration/test_nats_feed_status.py` 41 in 3.3 s | measured | `python -m pytest -o "pythonpath=src ." <file> -q -p no:cacheprovider`, timed with `date +%s.%N` either side | 2026-09-26 |
| P31. The four full commit messages in Steps (subject and wrapped body) pass `scripts/hooks/commit_msg_check.py` | measured | `commit_msg_check.check(message)` returned `[]` for each; longest line 70 characters | 2026-09-26 |
| P32. The database was down for this whole run | measured | `docker ps -a` at about 20:05Z: every booksmart container `Exited`, `timescaledb` `Exited (0) 23 minutes ago`; `docker compose ... exec timescaledb` returned `service "timescaledb" is not running` | 2026-09-26 |
| P33. The 60 s decision's pricing (32 of 141 held, all 11 born-decided among them) is NOT re-measured by this plan | measured | P32: no query could run. The figure stands as the basis of the 2026-09-25 decision, which this plan does not re-argue | 2026-09-26 |
| P34. No file under `src`, `tests` or `services` changed between `dc5db1eb` and `ed356e52`, so every `file:line` above holds at `ed356e52` | measured | `git diff --stat dc5db1eb ed356e52 -- src tests services` printed nothing, and `git rev-parse HEAD` printed `ed356e52...` in the same shell | 2026-09-26 |
| P35. The Steps below, applied to a copy of `ed356e52`, go red and green exactly as each step states: phase 1 red `11 failed` (6 `ModuleNotFoundError`, 4 `ImportError`, 1 `AssertionError`); phase 1 green `11 passed`; phase 2 red `3 failed, 11 passed` (2 `TypeError`, 1 `AssertionError`); phase 2 green `14 passed` | measured | `git archive ed356e52 src tests pyproject.toml` into the scratchpad, then the step's edits and `python -m pytest -o "pythonpath=src ." tests/signals/test_feed_age_gate.py -q -p no:cacheprovider` after each | 2026-09-26 |
| P36. On that copy with both phases applied, `tests/signals/test_episode_emission.py` gives `42 passed`, `tests/episodes/test_ledger_config.py` `48 passed`, `tests/test_specialist_live_runtime.py` `40 passed`, and `ruff check --no-cache` on the four touched files prints `All checks passed!` | measured | same copy, same command per file | 2026-09-26 |
| P37. Every mutant in the Steps mutation table is killed by the test named against it, on that copy | measured | scratchpad `fag_mutants.py`: 20 of 20 `KILLED`, and the file then back at `14 passed` | 2026-09-26 |
| P38. The new test file passes `scripts/test_hygiene.py` and the new files pass `scripts/comment_budget.py` (no violation; commentary 25 of 270 and 14 of 38 lines) | measured | `test_hygiene.findings_for_source(...)` returned `[]`; `comment_budget.violations(...)` returned `[]` for both | 2026-09-26 |
| P39. The files this plan edits are CRLF in the working tree and LF in the index (`core.autocrlf=true`) | measured | `git ls-files --eol src/booksmart/main.py src/booksmart/signals/episode_emission.py`: `i/lf w/crlf`; `grep -c $'\r$'` equals the line count for both | 2026-09-26 |
| P40. Wall time of the file-scoped pytest runs rises under host load: on the loaded host `tests/signals/test_feed_age_gate.py` took 13.7 s wall and `tests/signals/test_episode_emission.py` 28.1 s wall, against 5.3 s for the latter earlier the same evening (P30) | measured | `date +%s%N` either side of each run in the sandbox | 2026-09-26 |
| P41. At the base `f297eb8a` (main after rows 1, 2 and 7 merged) the neighbour files give the counts they gave at `dc5db1eb`: 40, 42, 48, and 41 for `tests/integration/test_nats_feed_status.py` | measured | `python -m pytest -o "pythonpath=src ." <file> -q -p no:cacheprovider` in the worktree at `f297eb8a`: `40 passed in 4.96s`, `42 passed in 1.85s`, `48 passed in 1.34s`, `41 passed in 1.05s` | 2026-09-27 |
| P42. The tree under `src` and `tests` at `f297eb8a` is the one whose full suite showed no failure | measured | `git diff --stat 464fc1bb f297eb8a -- src tests pyproject.toml` printed nothing; `PYTHONPATH=src python -m pytest tests -q` on `464fc1bb`, 2026-09-27 00:25:12Z to 00:31:05Z: `8581 passed, 1 skipped, 26 deselected, 242 warnings in 344.47s` | 2026-09-27 |
| P43. Each FIND anchor of Steps 2 and 4 matches exactly once at `f297eb8a` | measured | scratchpad `fag_anchor_check.py f297eb8a`: `count=1` for 2b, 2c, 4a, 4b, 4c, and 4d | 2026-09-27 |
| P44. O1: of the 100 episode emissions of September, up to 2026-09-25, all 100 have the metric in their window; 30 read over 60 s on the two-minute maximum, and 29 on the latest value at or before `generated_at`, which is what the gate reads | measured | O1's query as written below: `100 \| 100 \| 30`. The same rows with the latest value in the 10 minutes up to `generated_at` (`order by time desc limit 1`): `held_instant 29`, `unmeasured_inst 0` | 2026-09-27 |
| P45. The 30 fall on 12 dates, 2026-09-02 to 2026-09-24, at two-minute maximum ages of 61 s to 9,560 s. Twenty-eight are between 12:43Z and 16:54Z and the other two at 20:01Z and 20:57Z, so none is a 22:00Z reopen slot | measured | the per-row listing of O1's rows with `mx.age > 60`, product, `generated_at`, both ages | 2026-09-27 |
| P46. O2: 185 EMITTED attempts since 2026-09-01; `latency_ms` 63 at the median, 219 at p90, 2,379 at p99 | measured | O2's query as written below: `185 \| {63,218.6,2379.159999999991}` | 2026-09-27 |
| P47. O3: on M14's population, the 141 non-episode signals of 2026-09-01 to 2026-09-22, the gate's instant reading holds 31, against 32 on the two-minute maximum, and no row is unmeasured | measured | `signal_code not like 'EP%' and generated_at >= '2026-09-01' and generated_at < '2026-09-23'` returns 141, and its two-minute maximum reproduces M14's 32; the instant lateral as in P44: `held_instant 31`, `unmeasured_inst 0` | 2026-09-27 |

## Decisions

- **D1. Threshold: hold when the reading is strictly over 60 s.** Taken, not re-argued: the operator went with the dispatching session's recommendation on 2026-09-25 (D298: it stays that session's recommendation). `>` rather than `>=` matches the warning rule's `op: gt` on the same metric (P29); with a whole-second stamp read against a float clock, the two differ only on an exact tie. The tests use the literals `60.0` and `61.0`, never the constant, so a changed constant fails a test (mutant M5).
- **D2. Read the value through `feed.get_status()["bridge.feed_age_seconds"]` at the moment of the check.** It is computed at call time (P3), so there is no cached copy to go stale; if the status stream stops, the reading climbs (P9). Rejected: reading the `system_metrics` row or the monitoring registry gauge, which is a sampled copy of the same number and adds a cadence of staleness plus a database read to the emission path.
- **D3. A missing value fails CLOSED: the key present with `None` holds, with the reason `age=unmeasured limit=60s`.** With a `NatsFeed`, `None` means no status yet this process, a bridge that has seen no futures trade, or an unreadable stamp (P4, P5). None of those lets anyone say the data is current, and a gate's safe direction is to hold (the same inversion `_record_stale_feed_skip` documents at `main.py:651-654`). The distinct reason string keeps "unmeasured" apart from a number in the attempts table and the log. Rejected: `_record_stale_feed_skip`'s process-age grace for `None`, because `None` from the bridge lasts about one 5 s status interval after connect (P7), so the grace would buy at most one slot and add an exemption to pin.
- **D4. The key ABSENT from the status passes.** Only `NatsFeed` carries it (P14); gating synthetic and replay would take `FEED_MODE=synthetic` down with no bridge to blame. This is the one fail-open branch, and it can't be reached in production because production runs `NatsFeed` (P16). The test `test_the_live_feed_carries_the_key_the_gate_reads` runs the real `NatsFeed` so that a renamed key can't turn production into the absent case silently.
- **D5. The live-loop hold sits after `_record_stale_feed_skip` and before `get_live_specialist_bias`.** Before generation because `generate_signal` changes state before it returns (P19), so a hold after it would leave an `EMITTED` attempt, an invalidated opposing signal and a `SignalGenerated` event behind a signal that never went out. After the tick gate so that a dark tape keeps its existing `FEED_STALE` record and only a late-but-arriving tape gets the new reason. Rejected: a hold just before `_persist_and_deliver_live_signal` (reads the age a few seconds closer to the send, but leaves the state above behind).
- **D6. A held slot is recorded exactly like the tick gate's decline**: one `signal_attempts` row through the loop's own recorder, `reason="BRIDGE_FEED_STALE"`, `outcome=OUTCOME_SKIPPED`, `error_message` the predicate's string (`age=900s limit=60s` or `age=unmeasured limit=60s`), plus one WARNING line carrying `reason=bridge_feed_stale`. A new reason, not `FEED_STALE`, because "no ticks" and "late ticks" have different fixes. The reason is free text (P21), so no migration.
- **D7. The episode path is gated too, as phase 2.** The row says "no signal emits while the bridge's feed is stale", and the episode service is the second road to the same Telegram thread (P17), switched on for all three products (P18). The hold runs first in `on_armed`, before the count, the store and the send, so a held emission writes no row, spends no budget (P22) and sends nothing, and logs `episodes.emission_held_feed_stale` with `instrument`, `side`, `at` and `reason`. It reaches the service as an injected `feed_age_hold` callable so `signals/episode_emission.py` never touches a feed; `None` (the default) holds nothing, which keeps the store-only test arms unchanged. **This is my reading of the row (D298), and its cost is not measured**: the 32 of 141 figure covers the live loop only (OPEN O1). Phase 2 is separable, so if the operator's go names the live loop only, phase 2 is dropped whole and nothing in phase 1 changes.
- **D8. One predicate, in its own module** `src/booksmart/signals/feed_age_gate.py`, shared by both paths. A new concern gets its own module (AGENTS.md design principles), and the episode path must not import `main`.
- **D9. No exemption at a break reopen.** At the 22:00Z reopen the reading is about the length of the break until the first trade after the open, and every indicator holds pre-break state, which is the case the gate exists for. The boundary slot already skips on the bias check (P27), so the only change there is the recorded reason (`BRIDGE_FEED_STALE` instead of `NO_CURRENT_SPECIALIST_BIAS`). At the ES and NQ 16:30 ET halt reopen, the bridge-wide reading (P11) follows GC, which has no such halt (P28), so that slot is held only if no GC trade reached the bridge in the last 60 s. Rejected: copying D177's `open_since` exemption (R3).
- **D10. Separate constant from the warning rule's 60** (R2): the two numbers were decided apart and must retune apart.
- **D11. No bridge change.** The value the gate needs is already published (P3, P7, P11). The bridge-wide reading's two blind spots, a single-product lag and a backlog in the bridge's outbound queue (P11, P13), are recorded in Risks, not fixed here: a single product whose ticks stop is already held at 120 s (P26), and the incidents this gate answers were late stamps.
- **D12. It ships in the image.** No template key, no env var, nothing on the `config/` or `skills/` mounts, so there is no deploy-ordering check to run; the gate is live from the first process start on the rebuilt image, and not before.
- **D13. Comments and the record.** Code comments cite this plan's path, as `nats_feed.py:265` cites `tasks/feed-lag-2026-08-21.md`. The `Dnnn` row is the dispatching session's (deliverable 5), written after the green commits, with the next number after `grep -o "\*\*D[0-9]*\*\*" docs/work-inventory.md | sort -V | tail -1`.
- **D14. Review need check** (the dispatching session records it in DECIDED at dispatch): a review IS needed, because the change reaches the running system on the signal emission path and would be expensive to be wrong about. Scope: the four files in the CONTRACT's diff check and their direct callers.
- **D15. Every test goes in one new file, `tests/signals/test_feed_age_gate.py`, including the two episode-path arms.** Row 1 (`tasks/ledger-filing-2026-09-26.md`) edits `tests/signals/test_episode_emission.py` and `tests/episodes/test_ledger_config.py`, so a test appended to either would conflict at merge. The episode arms rebuild the six-promotion `EpisodeArmed` fixture in about 25 lines rather than importing it. Rejected: appending to `test_episode_emission.py` (the merge conflict), and importing its `_armed_event` (`tests/` has no `__init__.py` while `tests/signals/` does, so the import path is fragile and couples two test files).
- **D16. The implementer runs only `tests/signals/test_feed_age_gate.py` and `ruff` on the touched files.** That file stays under 30 s even on a loaded host (P40); the three neighbouring files reached 28 s wall under load (P40), too close to Cline's 30 s kill, so they belong to the dispatching session with the full suite.
- **D17. The live-loop helper takes no threshold argument.** The predicate owns the one 60 s constant (D8), and the AST wiring test pins the four keywords the call passes. Rejected: mirroring `_record_stale_feed_skip`'s `threshold_seconds=` keyword, which would put the number at two places and let the call site pass a different one.

## Steps

Two phases, four commits, no prefactor: nothing has to move before the new behaviour fits. Phase 1 is the live loop; phase 2 is the episode path and can be dropped whole (D7).

**Rules for the implementer, for every step:**

- Work in the worktree the dispatching session gives you. All paths are relative to its root.
- Edit existing files with your file-edit tool (find and replace), never with `sed`. The files are CRLF on disk (P39); your edit tool keeps that. Create new files with LF endings; git converts them.
- The only test command you run is:

  ```
  python -m pytest -o "pythonpath=src ." tests/signals/test_feed_age_gate.py -q -p no:cacheprovider
  ```

  It took 1 to 5 s of pytest time and at most 14 s of wall time on this host (P35, P40). Don't run any other test file, and don't run the whole suite: the dispatching session does that.
- The lint command is `python -m ruff check --no-cache <the files the step touched>`. Its passing output is `All checks passed!`.
- Stage only the files the step names, with `git add <path>`. Write the step's commit message, exactly as given (subject, blank line, body lines already wrapped under 72 characters), into the untracked file `feed-age-commit-msg.txt` in the worktree root with your file tool, then run `git commit -F feed-age-commit-msg.txt`. Never stage that file; delete it after step 4. The four messages pass `scripts/hooks/commit_msg_check.py` as written (P31); don't rewrap or reword them. The pre-commit hook runs ruff and three gates on the staged files. **Never pass `--no-verify`.** If the hook refuses, or the commit is killed at 30 s, stop and report the output; don't work around it.
- If a command prints something other than the expected result named in the step, stop and report the full output. Don't change a test to make it pass, and don't change the plan's text.

### Step 1 (red, phase 1): pin the live-loop hold

Create `tests/signals/test_feed_age_gate.py` with exactly this content:

```python
"""The bridge feed-age hold: a late tape emits nothing.

The shipped gate reads the Python-side tick age, which measures arrival and so
reads near zero on a tape that arrives late. These arms pin the hold on the
bridge's own stamp. Plan and mutation table: tasks/feed-age-gate-2026-09-26.md.
"""

from __future__ import annotations

import ast
import inspect
import logging
from datetime import datetime, timezone

_SLOT_AT = datetime(2026, 9, 22, 14, 10, tzinfo=timezone.utc)


class _FeedReporting:
    """A feed whose bridge reports ``age`` as its feed age."""

    def __init__(self, age: float | None) -> None:
        self.age = age

    def get_status(self) -> dict:
        return {"bridge.feed_age_seconds": self.age}


class _FeedWithoutABridge:
    """The synthetic and replay shape: no bridge key at all."""

    def get_status(self) -> dict:
        return {"state": "STREAMING", "feed_type": "synthetic"}


def _hold(feed):
    from booksmart.signals.feed_age_gate import bridge_feed_age_hold

    return bridge_feed_age_hold(feed)


def test_a_late_bridge_feed_holds_the_signal():
    assert _hold(_FeedReporting(61.0)) == "age=61s limit=60s"


def test_the_limit_itself_is_not_late():
    assert _hold(_FeedReporting(60.0)) is None


def test_a_healthy_feed_passes():
    assert _hold(_FeedReporting(6.0)) is None


def test_an_unmeasured_age_holds_rather_than_passes():
    assert _hold(_FeedReporting(None)) == "age=unmeasured limit=60s"


def test_a_feed_without_a_bridge_is_left_alone():
    assert _hold(_FeedWithoutABridge()) is None


def test_the_live_feed_carries_the_key_the_gate_reads():
    """A renamed key would turn production into the no-bridge case silently."""
    from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig

    feed = NatsFeed(config=NatsFeedConfig(url="nats://test:4222"))

    assert _hold(feed) == "age=unmeasured limit=60s"


def _recorder():
    """Stand-in for ``_record_specialist_live_pipeline_skip``."""
    calls: list[dict] = []

    async def record(**kwargs):
        calls.append(kwargs)
        return len(calls)

    return calls, record


async def _slot(feed):
    """Run the live loop's hold on one slot. Returns (held, recorded)."""
    from booksmart.main import _record_bridge_feed_age_skip

    calls, record = _recorder()
    held = await _record_bridge_feed_age_skip(
        instrument="GCZ6:COMEX", slot_at=_SLOT_AT, feed=feed, record=record
    )
    return held, calls


async def test_a_late_slot_is_held_and_leaves_an_attempt_row(caplog):
    from booksmart.signals import attempts as signal_attempts

    with caplog.at_level(logging.WARNING, logger="booksmart.main"):
        held, calls = await _slot(_FeedReporting(900.0))

    assert held is True
    assert len(calls) == 1, f"expected one attempt row for a held slot, recorded {calls}"
    assert calls[0]["reason"] == "BRIDGE_FEED_STALE"
    assert calls[0]["outcome"] == signal_attempts.OUTCOME_SKIPPED
    assert calls[0]["error_message"] == "age=900s limit=60s"
    assert calls[0]["instrument"] == "GCZ6:COMEX"
    assert calls[0]["slot_at"] == _SLOT_AT
    assert any("reason=bridge_feed_stale" in r.getMessage() for r in caplog.records), (
        "a held slot must log why it was held"
    )


async def test_an_unmeasured_slot_is_held_and_says_so():
    held, calls = await _slot(_FeedReporting(None))

    assert held is True
    assert [c["error_message"] for c in calls] == ["age=unmeasured limit=60s"]


async def test_a_fresh_slot_passes_and_records_nothing():
    held, calls = await _slot(_FeedReporting(6.0))

    assert held is False
    assert calls == []


async def test_a_slot_on_a_feed_without_a_bridge_passes():
    held, calls = await _slot(_FeedWithoutABridge())

    assert held is False
    assert calls == []


def _main_tree() -> ast.Module:
    import booksmart.main as main_module

    return ast.parse(inspect.getsource(main_module))


def _calls_named(root: ast.AST, name: str) -> list[ast.Call]:
    return [
        node
        for node in ast.walk(root)
        if isinstance(node, ast.Call)
        and (
            (isinstance(node.func, ast.Name) and node.func.id == name)
            or (isinstance(node.func, ast.Attribute) and node.func.attr == name)
        )
    ]


def test_the_live_loop_holds_on_bridge_feed_age_before_any_work():
    """The arms above pin the helper; this pins that the loop calls it, and where.

    The loop stands up a database, NATS and a bot, so its wiring is read from
    source, as ``test_specialist_live_runtime`` does for the tick gate.
    """
    loops = [
        node
        for node in ast.walk(_main_tree())
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "specialist_live_signal_loop"
    ]
    assert len(loops) == 1, "no specialist_live_signal_loop found - the parse is wrong"
    gates = [
        node
        for node in ast.walk(loops[0])
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.Await)
        and _calls_named(node.test, "_record_bridge_feed_age_skip")
    ]
    assert len(gates) == 1, "the live loop does not gate on bridge feed age"
    gate = gates[0]
    assert [type(s) for s in gate.body] == [ast.Continue], "a held slot must end the slot"
    wiring = {k.arg: ast.unparse(k.value) for k in gate.test.value.keywords}
    assert wiring == {
        "instrument": "active_instrument",
        "slot_at": "slot_at",
        "feed": "feed",
        "record": "_record_specialist_live_pipeline_skip",
    }
    tick_gate = _calls_named(loops[0], "_record_stale_feed_skip")
    bias_reads = _calls_named(loops[0], "get_live_specialist_bias")
    assert tick_gate and bias_reads, "the loop's landmarks are gone - the parse is wrong"
    assert tick_gate[0].lineno < gate.lineno < min(b.lineno for b in bias_reads), (
        "the hold must sit after the tick gate and before the bias read"
    )
```

-> verify:

1. The test command prints `11 failed`, with these errors and no others (P35):
   - `ModuleNotFoundError: No module named 'booksmart.signals.feed_age_gate'` for the 6 tests from `test_a_late_bridge_feed_holds_the_signal` to `test_the_live_feed_carries_the_key_the_gate_reads`;
   - `ImportError: cannot import name '_record_bridge_feed_age_skip' from 'booksmart.main'` for the 4 `slot` tests;
   - `AssertionError: the live loop does not gate on bridge feed age` for `test_the_live_loop_holds_on_bridge_feed_age_before_any_work`.
2. `python -m ruff check --no-cache tests/signals/test_feed_age_gate.py` prints `All checks passed!`.
3. Commit only `tests/signals/test_feed_age_gate.py`, with this message:

   ```
   test(signals): pin the bridge feed-age hold

   The shipped gate reads the Python-side tick age, which reads near zero
   on a late tape that still arrives. Pin a hold on the bridge's own feed
   age at 60 s, red until the gate exists.

   Plan: tasks/feed-age-gate-2026-09-26.md
   ```

### Step 2 (green, phase 1): the predicate and the live-loop hold

**2a.** Create `src/booksmart/signals/feed_age_gate.py` with exactly this content:

```python
"""Hold a signal while the bridge's own feed runs late.

The Python-side tick age measures arrival, so it reads near zero on a late tape
that still arrives. The bridge's stamp measures the data. Plan and pricing:
tasks/feed-age-gate-2026-09-26.md.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from booksmart.feeds.base import BaseFeed

# A6, decided 2026-09-25: priced on 141 September signals (32 held).
BRIDGE_FEED_AGE_LIMIT_SECONDS = 60.0

_KEY = "bridge.feed_age_seconds"


def bridge_feed_age_hold(feed: BaseFeed) -> str | None:
    """The reason to hold a signal on the bridge's feed age, or None to send it.

    Returns:
        ``age=<n>s limit=60s`` over the limit, ``age=unmeasured limit=60s`` when
        the feed carries the key without a value, and None within the limit or
        when the feed has no bridge at all (synthetic and replay).
    """
    status = feed.get_status()
    if _KEY not in status:
        return None
    age = status[_KEY]
    limit = f"limit={BRIDGE_FEED_AGE_LIMIT_SECONDS:.0f}s"
    if age is None:
        return f"age=unmeasured {limit}"
    if age <= BRIDGE_FEED_AGE_LIMIT_SECONDS:
        return None
    return f"age={age:.0f}s {limit}"
```

**2b.** In `src/booksmart/main.py`, find this text (it occurs once, at the end of `_record_stale_feed_skip`):

```python
        error_message=f"age={measured} threshold={threshold_seconds:.0f}s",
    )
    return True


def _regime_tick_due(
```

Replace it with:

```python
        error_message=f"age={measured} threshold={threshold_seconds:.0f}s",
    )
    return True


async def _record_bridge_feed_age_skip(
    *,
    instrument: str,
    slot_at: datetime,
    feed,
    record,
) -> bool:
    """Hold a slot while the bridge's own feed runs late. Returns True when held.

    ``_record_stale_feed_skip`` cannot see this case: it measures arrival, and a
    late tape still arrives. ``record`` is the same persistence callable, so a
    held slot leaves an attempt row (tasks/feed-age-gate-2026-09-26.md).
    """
    from .signals import attempts as signal_attempts
    from .signals.feed_age_gate import bridge_feed_age_hold

    held = bridge_feed_age_hold(feed)
    if held is None:
        return False
    logger.warning(
        "Specialist live loop: slot HELD slot=%s reason=bridge_feed_stale %s",
        slot_at.isoformat(),
        held,
    )
    await record(
        instrument=instrument,
        slot_at=slot_at,
        reason="BRIDGE_FEED_STALE",
        outcome=signal_attempts.OUTCOME_SKIPPED,
        error_message=held,
    )
    return True


def _regime_tick_due(
```

**2c.** In `src/booksmart/main.py`, find this text (it occurs once, inside `specialist_live_signal_loop`, 16-space indent):

```python
                    process_started_at=_PROCESS_STARTED_AT,
                ):
                    continue

                snapshot = orchestrator.get_live_specialist_bias()
```

Replace it with:

```python
                    process_started_at=_PROCESS_STARTED_AT,
                ):
                    continue

                # A late tape still arrives, so the gate above reads it as live.
                if await _record_bridge_feed_age_skip(
                    instrument=active_instrument,
                    slot_at=slot_at,
                    feed=feed,
                    record=_record_specialist_live_pipeline_skip,
                ):
                    continue

                snapshot = orchestrator.get_live_specialist_bias()
```

-> verify:

1. The test command prints `11 passed`.
2. `python -m ruff check --no-cache src/booksmart/signals/feed_age_gate.py src/booksmart/main.py` prints `All checks passed!`.
3. Commit only `src/booksmart/signals/feed_age_gate.py` and `src/booksmart/main.py`, with this message:

   ```
   feat(signals): hold live slots on bridge feed age

   A live slot is held, before the bias read, while the bridge's
   feed_age_seconds is over 60 s or unmeasured. The hold writes a SKIPPED
   attempt with reason BRIDGE_FEED_STALE and logs a warning.

   Plan: tasks/feed-age-gate-2026-09-26.md
   ```

### Step 3 (red, phase 2): pin the episode-path hold

Append this text to the END of `tests/signals/test_feed_age_gate.py`, after the last line of `test_the_live_loop_holds_on_bridge_feed_age_before_any_work`, with two blank lines before it:

```python
def test_main_holds_episode_emissions_on_bridge_feed_age():
    """The emission service is built once, and that site must pass the hold."""
    sites = _calls_named(_main_tree(), "EpisodeEmissionService")
    assert len(sites) == 1, "more than one construction site, so this arm is blind"
    passed = [ast.unparse(k.value) for k in sites[0].keywords if k.arg == "feed_age_hold"]
    assert passed == ["lambda: bridge_feed_age_hold(feed)"], (
        "the episode path must hold on the live feed's bridge age"
    )


def _armed_event():
    """An ``EpisodeArmed`` the real ledger produced, first of its killzone.

    Six promotions at 14:00Z on 2026-08-25, inside NEW_YORK, put the long case
    on the 0.60 threshold, as ``test_episode_emission`` drives it, so the first
    code is ``EP250826NY1``.
    """
    from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
    from booksmart.episodes.ledger import BiasLedger, EpisodeArmed

    at = datetime(2026, 8, 25, 14, 0, tzinfo=timezone.utc)
    ledger = BiasLedger("GCZ6")
    for _ in range(6):
        ledger.observe(
            EpisodeEvent(
                episode_type="STOP_RUN_RECLAIM",
                instrument="GCZ6",
                side="LONG",
                level_price=3408.0,
                verdict=EpisodeVerdict.PROMOTED,
                opened_at=datetime(2026, 8, 25, 13, 55, tzinfo=timezone.utc),
                resolved_at=at,
                session_bucket="NEW_YORK",
                instant_regime="TRENDING_LONG",
                confirmed_regime="TRENDING_LONG",
            )
        )
    decision = ledger.emission_check("LONG", at, enabled=True)
    assert decision.emit, "fixture must arm the gate"
    return EpisodeArmed(instrument="GCZ6", decision=decision, changelog=None)


def _subscribed(hold, delivered: list[dict]):
    """A bus with the emission service on it, sending into ``delivered``."""
    from booksmart.core.event_bus import EventBus
    from booksmart.signals.episode_emission import EpisodeEmissionService

    async def deliver(payload: dict) -> None:
        delivered.append(payload)

    bus = EventBus()
    service = EpisodeEmissionService(max_per_session=3, deliver=deliver, feed_age_hold=hold)
    service.subscribe(bus)
    return bus


async def test_a_late_feed_holds_an_armed_emission_out_of_the_store_and_the_send(bd_session):
    from structlog.testing import capture_logs

    from booksmart.signals.repository import get_signal_by_code

    delivered: list[dict] = []
    bus = _subscribed(lambda: "age=900s limit=60s", delivered)
    # Built outside the capture: the real ledger logs `episodes.` lines of its own.
    event = _armed_event()
    with capture_logs() as logs:
        await bus.publish(event)

    assert await get_signal_by_code("EP250826NY1", instrument="GCZ6") is None
    assert delivered == []
    held = [e for e in logs if e["event"] == "episodes.emission_held_feed_stale"]
    assert [e["reason"] for e in held] == ["age=900s limit=60s"], (
        f"a held emission must log why; logged {[e['event'] for e in logs]}"
    )


async def test_a_fresh_feed_lets_an_armed_emission_through(bd_session):
    from booksmart.signals.repository import get_signal_by_code

    delivered: list[dict] = []
    bus = _subscribed(lambda: None, delivered)
    await bus.publish(_armed_event())

    assert await get_signal_by_code("EP250826NY1", instrument="GCZ6") is not None
    assert [p["id"] for p in delivered] == ["EP250826NY1"]
```

-> verify:

1. The test command prints `3 failed, 11 passed`, with these errors and no others (P35):
   - `AssertionError: the episode path must hold on the live feed's bridge age` for `test_main_holds_episode_emissions_on_bridge_feed_age`;
   - `TypeError: EpisodeEmissionService.__init__() got an unexpected keyword argument 'feed_age_hold'` for the two tests that start `test_a_late_feed_holds` and `test_a_fresh_feed_lets`.
2. `python -m ruff check --no-cache tests/signals/test_feed_age_gate.py` prints `All checks passed!`.
3. Commit only `tests/signals/test_feed_age_gate.py`, with this message:

   ```
   test(episodes): pin the feed-age hold on emissions

   The episode service is the second road to the signals thread. Pin that
   an armed emission is held out of the store and the send while the
   bridge feed is late, and that main passes the hold at its one
   construction site.

   Plan: tasks/feed-age-gate-2026-09-26.md
   ```

### Step 4 (green, phase 2): the episode-path hold

**4a.** In `src/booksmart/signals/episode_emission.py`, find:

```python
        deliver: Callable[[dict[str, Any]], Awaitable[None]] | None = None,
    ) -> None:
        self.max_per_session = max_per_session
        # None persists and sends nothing, which is what the store-only arms
        # exercise. The running process always passes one.
        self._deliver = deliver
```

Replace it with:

```python
        deliver: Callable[[dict[str, Any]], Awaitable[None]] | None = None,
        feed_age_hold: Callable[[], str | None] | None = None,
    ) -> None:
        self.max_per_session = max_per_session
        # None persists and sends nothing, which is what the store-only arms
        # exercise. The running process always passes one.
        self._deliver = deliver
        # None holds nothing. The running process passes the bridge feed-age
        # gate, whose reason string is logged (tasks/feed-age-gate-2026-09-26.md).
        self._feed_age_hold = feed_age_hold
```

**4b.** In the same file, find (the end of the `on_armed` docstring and the line after it):

```python
        store that answered no stops the send (P7-2).
        """
        emitter = EpisodeEmitter(
```

Replace it with:

```python
        store that answered no stops the send (P7-2).
        """
        held = self._feed_age_hold() if self._feed_age_hold is not None else None
        if held is not None:
            logger.warning(
                "episodes.emission_held_feed_stale",
                instrument=event.instrument,
                side=event.decision.side,
                at=event.decision.at.isoformat(),
                reason=held,
            )
            return
        emitter = EpisodeEmitter(
```

**4c.** In `src/booksmart/main.py`, find:

```python
    from .signals.episode_emission import fan_out
    from .websocket.serializers import serialize_signal_generated
```

Replace it with:

```python
    from .signals.episode_emission import fan_out
    from .signals.feed_age_gate import bridge_feed_age_hold
    from .websocket.serializers import serialize_signal_generated
```

**4d.** In `src/booksmart/main.py`, find:

```python
        deliver=fan_out(("telegram", bot.broadcast_signal), ("ws", _ws_deliver)),
    )
    emission_service.subscribe(event_bus)
```

Replace it with:

```python
        deliver=fan_out(("telegram", bot.broadcast_signal), ("ws", _ws_deliver)),
        feed_age_hold=lambda: bridge_feed_age_hold(feed),
    )
    emission_service.subscribe(event_bus)
```

-> verify:

1. The test command prints `14 passed`.
2. `python -m ruff check --no-cache src/booksmart/signals/episode_emission.py src/booksmart/main.py` prints `All checks passed!`.
3. Commit only `src/booksmart/signals/episode_emission.py` and `src/booksmart/main.py`, with this message:

   ```
   feat(episodes): hold emissions on bridge feed age

   An armed emission is held before the budget count, the store and the
   send while the bridge feed is over 60 s or unmeasured. It logs
   episodes.emission_held_feed_stale with the reason.

   Plan: tasks/feed-age-gate-2026-09-26.md
   ```

Then delete `feed-age-commit-msg.txt`, run `git status --short` (expected: no output), and report the four commit shas.

### After the implementer: the dispatching session

These are outside the implementer's reach (Cline's 30 s cap, the shared tables, the operator's gates):

1. Before dispatch: date the CONTRACT's `**FROZEN:**` line, record D14's review need check in DECIDED, and update NEXT with the dispatch facts (worktree, base sha, brief path, the `git log` that shows the leg's commits).
2. After the leg: check each red commit alone fails as Steps names (`git checkout <sha>` in the worktree, then the test command), then return to the branch head.
3. Run the neighbours: the test command on `tests/test_specialist_live_runtime.py`, `tests/signals/test_episode_emission.py` and `tests/episodes/test_ledger_config.py` (expected `40 passed`, `42 passed`, `48 passed`), then `PYTHONPATH=src python -m pytest tests -q`, `python -m ruff check --no-cache src scripts tests`, and `python scripts/vale_changed.py` for this plan's prose.
4. Run the mutation table below on the branch head. Apply each mutant with an editor, run the test command, check the named test fails, then undo the edit in the editor. Don't revert with `git checkout --` while anything is uncommitted.
5. Allocate the `Dnnn` (D13) and write its row in `docs/work-inventory.md`: the 60 s gate on the bridge feed age across both paths, fail-closed on unmeasured, the ruled-out causes R1 to R5, and the attribution in D1.
6. Run O1 to O3 once the database is up.
7. The review (D14), then the rebuild and deploy only after the operator's go in words. The gate is live from the first process start on the new image (D12).

### Mutation table

Each row was applied to a copy of `ed356e52` with both phases in place, and each was killed (P37). The seam is the one the trader sees: whether a slot or an emission is held, and the attempt row or log line that says so.

| id | break | killed by |
|---|---|---|
| M1 | `if age <= BRIDGE_FEED_AGE_LIMIT_SECONDS:` to `<` | `test_the_limit_itself_is_not_late` |
| M2 | `return f"age=unmeasured {limit}"` to `return None` (fail open) | `test_an_unmeasured_age_holds_rather_than_passes`, `test_the_live_feed_carries_the_key_the_gate_reads`, `test_an_unmeasured_slot_is_held_and_says_so` |
| M3 | absent key returns a hold instead of None | `test_a_feed_without_a_bridge_is_left_alone`, `test_a_slot_on_a_feed_without_a_bridge_passes` |
| M4 | in `feeds/nats_feed.py`, rename the `"bridge.feed_age_seconds"` status key | `test_the_live_feed_carries_the_key_the_gate_reads` |
| M5 | `BRIDGE_FEED_AGE_LIMIT_SECONDS = 60.0` to `120.0` | `test_a_late_bridge_feed_holds_the_signal` (and four more) |
| M6 | drop the `await` before `record(` in `_record_bridge_feed_age_skip` | `test_a_late_slot_is_held_and_leaves_an_attempt_row`, `test_an_unmeasured_slot_is_held_and_says_so` |
| M7 | `outcome=signal_attempts.OUTCOME_SKIPPED` to `OUTCOME_PIPELINE_ERROR` in the new helper | `test_a_late_slot_is_held_and_leaves_an_attempt_row` |
| M8 | the new helper's final `return True` to `return False` | `test_a_late_slot_is_held_and_leaves_an_attempt_row`, `test_an_unmeasured_slot_is_held_and_says_so` |
| M9 | delete the loop's `if await _record_bridge_feed_age_skip(...): continue` block | `test_the_live_loop_holds_on_bridge_feed_age_before_any_work` |
| M10 | move that block after `snapshot = orchestrator.get_live_specialist_bias()` | same |
| M11 | the block's `continue` to `pass` | same |
| M12 | move that block above the tick gate's `if await _record_stale_feed_skip(` | same |
| M13 | delete `error_message=held,` from the helper's `record` call | `test_a_late_slot_is_held_and_leaves_an_attempt_row`, `test_an_unmeasured_slot_is_held_and_says_so` |
| M14 | `if age <= ...: return None` to `if age > ...: return None` | `test_a_late_bridge_feed_holds_the_signal`, `test_a_healthy_feed_passes` (and three more) |
| M15 | the loop call's `instrument=active_instrument` to `instrument="GC"` | `test_the_live_loop_holds_on_bridge_feed_age_before_any_work` |
| E1 | `held = self._feed_age_hold() if ...` to `held = None` | `test_a_late_feed_holds_an_armed_emission_out_of_the_store_and_the_send` |
| E2 | move the hold block in `on_armed` to just before `if self._deliver is None:` (after the store) | same (the store assertion) |
| E3 | delete the `logger.warning("episodes.emission_held_feed_stale", ...)` call (a silent hold) | same (the log assertion) |
| E4 | delete `feed_age_hold=lambda: bridge_feed_age_hold(feed),` from `main.py` | `test_main_holds_episode_emissions_on_bridge_feed_age` |
| E5 | `if held is not None:` to `if True:` in `on_armed` (always hold) | `test_a_fresh_feed_lets_an_armed_emission_through` |

## Risks and escalation

**High-risk surface: yes.** Both phases change the signal emission path: the specialist live loop's slot handling in `main.py` and `EpisodeEmissionService.on_armed`. That's why every step carries literal text, why the mutation table runs, and why D14 calls for a review before the merge. Nothing here touches schema, concurrency primitives, or production data: the hold writes one `signal_attempts` row through the existing recorder and returns before the episode path's lock (P22).

What could force a stop, and what the implementer does:

- **An anchor doesn't match exactly once.** Stop and report. It means `main.py` or `episode_emission.py` moved after `ed356e52`. The dispatching session re-reads the file and re-issues the anchor; the implementer never picks a nearby spot itself.
- **A red run fails with an error other than the one the step names.** Stop and report. For example, a collection error, or `AttributeError` on `NatsFeedConfig`, means the base moved.
- **The pre-commit hook refuses, or a command is killed at 30 s.** Stop and report. `--no-verify` is never the answer.

Known limits of the gate, accepted by D11 and not fixed here:

- **Bridge-wide, not per product** (P11, P12). One product's tape can stop while another's trades keep the stamp fresh. The shipped tick gate still holds that product at 120 s (P26). A single product that is LATE while the others are on time is not seen. The incidents were late on all three products through one main connection (R5).
- **Blind to the bridge's own outbound backlog** (P13). The stamp is taken at enqueue, so a backlog between the bridge's queue and NATS reads fresh.
- **The age is read before generation, not at the send** (D5). A feed that goes stale during `generate_signal` still sends. `signal_attempts.latency_ms` on EMITTED rows is time inside `generate_signal` (`ai/orchestrator.py:1284` start, `:1854` the EMITTED record), so O2 measures that window.
- **Up to about 6 s of over-statement** (P10). A true age of 55 s can read 61 s and hold. That is the fail-safe direction and sits well inside the 60 s margin the operator took.
- **The pricing read a two-minute maximum; the gate reads one instant.** `tasks/plan-geometry-2026-09-22.md` M13 and M14 took the maximum of the metric over the two minutes up to `generated_at`. The gate reads the value at the check, so on a recovering feed it holds slightly less than 32 of 141. O3 measures the instant reading.
- **The persisted metric can't show an unmeasured period.** `monitoring/service.py:765-769` sets the `bridge.feed_age_seconds` gauge only when the value is not None, and the registry flushes the last gauge value every cycle (`monitoring/registry.py:85-95`). So a period in which the gate would hold on `age=unmeasured` (D3) appears in `system_metrics` as a repeat of the last number. O1 and O3 therefore undercount holds of that kind. That's an effect on the measurement, not on the gate.

Behaviour the operator should know changes at deploy (this changes what the trader receives, so it's the operator's decision; the 60 s threshold is already taken):

- **Fewer live signals.** Priced at 32 of 141 in September (P33), 21 of them live at birth.
- **Fewer episode emissions** (phase 2). The cost isn't measured (O1). If the go in words names the live loop only, drop phase 2 whole: steps 3 and 4, the `test_main_holds_episode_emissions_on_bridge_feed_age` row, and the E mutants.
- **The recorded reason changes on some slots.** At the 22:00Z reopen, the boundary slot's reason can become `BRIDGE_FEED_STALE` where it used to be `NO_CURRENT_SPECIALIST_BIAS` (D9, P27). Anything that counts `signal_attempts` by reason will see a new value. P21's grep found no code under `src`, `alembic`, `scripts` or `frontend/src` that enumerates the reasons; a query kept outside the repo could still count them.
- **A new WARNING log line**, `reason=bridge_feed_stale`, on every held slot, at most one per slot. This plan adds no Telegram alert: the existing `bridge.feed_age_seconds` warning and critical rules (P29) already page on the same condition.

Merge and deploy:

- **No file overlap with row 1** (`tasks/ledger-filing-2026-09-26.md`). Its CONTRACT check 8 names nine files, none of which this plan touches, and its anti-goals forbid a change to `signals/episode_emission.py` (`:62-66`, `:74-75` of that file, read 2026-09-26). Row 1 changes which case FLOW_ABSORPTION and a held LEVEL_RESOLUTION file into; this plan's episode fixture uses STOP_RUN_RECLAIM only, so row 1 can't disarm it.
- **Live only after the rebuild** (D12). Until the image is rebuilt and the three product containers are recreated, the running system has no gate. Nothing is on a live mount, so there's no deploy-ordering check and nothing takes effect early.
- **No C# change and no .NET SDK needed** (D11).

## Open items

**Measured 2026-09-27, with the database up:** O1 is P44 and P45, O2 is P46, and O3 is P47. O2's p99 is 2.4 s, far under 30 s, so no second read is needed. The texts below are kept as the queries that were run.

None blocks implementation. O1 to O3 need the database, which was down for this whole run (P32). Before each, confirm the schemas: `select table_schema, table_name from information_schema.tables where table_name in ('signals', 'signal_attempts', 'system_metrics');` (expected `booksmart_data.signals`, `booksmart_data.signal_attempts`, `public.system_metrics`). Run through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "..."`.

- **O1. What phase 2 costs.** How many September episode emissions the gate would have held, using the pricing's own method (the maximum over the two minutes up to `generated_at`, with the product as the metric's `instrument`):

  ```sql
  select count(*) as n_ep,
         count(m.age) as n_with_metric,
         count(*) filter (where m.age > 60) as held_at_60
  from booksmart_data.signals s
  left join lateral (
    select max(value) as age from public.system_metrics
    where component = 'bridge' and metric_name = 'feed_age_seconds'
      and instrument = left(s.instrument, 2)
      and time > s.generated_at - interval '2 minutes' and time <= s.generated_at
  ) m on true
  where s.signal_code like 'EP%' and s.generated_at >= '2026-09-01';
  ```

  A zero `n_ep` is not "no cost": check first that `select count(*) from booksmart_data.signals where signal_code like 'EP%'` is non-zero over all time. The operator's go in words settles whether phase 2 ships (D7).
- **O2. How long the gap is between the check and the send.** `select count(*), percentile_cont(array[0.5, 0.9, 0.99]) within group (order by latency_ms) from booksmart_data.signal_attempts where outcome = 'EMITTED' and created_at >= '2026-09-01';`. If p99 is over about 30 s, a second read just before `_persist_and_deliver_live_signal` deserves a row in `docs/work-inventory.md`. It would be a later change, not this one: D5 and R1 hold for now.
- **O3. The catch at the instant.** Re-run M14's count for the live-loop signals with the latest value at or before `generated_at` (`order by time desc limit 1` inside the lateral) in place of the two-minute maximum, to see how far the gate as built differs from the 32 of 141 it was priced at.

## Working notes

Established this run, against `dc5db1eb`:

- W1. `bridge.feed_age_seconds` is computed in Python at CALL time, not stored: `NatsFeed.get_status()` returns `_feed_age_seconds(bridge_status.get("last_trade_ssboe"))` (`src/booksmart/feeds/nats_feed.py:630-632`), and `_feed_age_seconds` is `max(0.0, now_utc - stamp)`, `None` for a stamp that is absent, unreadable or `<= 0` (`nats_feed.py:259-282`).
- W2. `last_trade_ssboe` arrives in the `rithmic.status` JSON, handled by its own NATS subscription callback `_on_status_message` (`nats_feed.py:408`, `:1066-1071`), not through the tick event queue, so a backed-up tick queue does not delay it.
- W3. The bridge publishes `rithmic.status` every 5 s (`services/rithmic-bridge/src/Nats/NatsPublisher.cs:380` `Task.Delay(TimeSpan.FromSeconds(5))`, `:389-390` publish).
- W4. `LastTradeSsboe` is overwritten by EVERY non-option trade on the bridge, whatever the symbol (`NatsPublisher.cs:156-160`). One bridge serves GC, ES and NQ, so the metric is bridge-wide: it sees a bridge-wide lag and cannot see a single product's stall.
- W5. `LastTradeSsboe` is set in `PublishTrade`, which enqueues the tick for NATS (`NatsPublisher.cs:149-151`). A backlog in the bridge's OWN outbound queue after that point would therefore read fresh. The measured incidents were upstream of that (the stamp itself was late), so this is a known blind spot, not the incident's mechanism.
- W6. Consequence of W1 to W3: if status messages stop arriving, the stored stamp ages with the wall clock and the reading climbs past any limit. A stale COPY of the value fails toward holding by construction. With status flowing, the reading over-states the true last-trade age by at most one status interval (5 s) plus the 1 s truncation of an epoch-second stamp.
- W7. `None` from a `NatsFeed` has exactly these causes: no status received yet this process (`_last_status` None, `nats_feed.py:335`, `:600`), a bridge that has seen no futures trade since it started (stamp 0), or an unreadable stamp. `tests/integration/test_nats_feed_status.py:604-617` pins all three to `None`.
- W8. Synthetic and replay feeds do not carry the key at all (`feeds/simulator/synthetic_feed.py:155-166`, `feeds/simulator/replay_feed.py:158-173`). `BaseFeed.get_status` is abstract (`feeds/base.py:60-63`), so every feed has the method.
- W9. The shipped gate reads the Python-side tick age: `_record_stale_feed_skip` (`src/booksmart/main.py:608-684`), called in `specialist_live_signal_loop` at `main.py:5805-5815` with `FEED_STALE_THRESHOLD_SECONDS = 120` (`monitoring/service.py:68`). `last_tick_age_seconds` is `time.monotonic() - self._last_tick_time` (`nats_feed.py:918-922`): time since the last ACCEPTED tick, so it reads near zero whenever late ticks keep arriving. That is why it read 0.01 to 0.2 s on 08-31.
- W10. There are TWO live emission paths to the signals thread:
  - the specialist live loop: `specialist_live_signal_loop` -> `orchestrator.generate_signal` -> `_persist_and_deliver_live_signal` -> `bot.broadcast_signal` (`main.py:5859-5900`, `:870-922`);
  - the episode path: `EpisodeEmissionService.on_armed` persists and delivers through `fan_out(("telegram", bot.broadcast_signal), ("ws", _ws_deliver))` (`main.py:3552-3556`, `signals/episode_emission.py:275-336`). It is armed on all three products (`config/templates/gc-default.yaml:153`, `es-draft.yaml:185`, `nq-draft.yaml:193`, `emission_enabled: true`).
  - The shadow loop (`_shadow_loop_once`, `main.py:1007-1057`) posts to the staging thread only, which no profile whitelists; out of scope.
- W11. `generate_signal` has side effects on the emit path before it returns: it invalidates opposing active signals, stores the signal in `_active_signals`, publishes `SignalGenerated` on the event bus, records an `EMITTED` attempt and sets the cooldown state (`ai/orchestrator.py:1802-1868`). A hold placed AFTER it would have to undo all of that, so the live-loop gate goes BEFORE generation.
- W12. The live loop's existing skips record through `_record_specialist_live_pipeline_skip` (`main.py:925-986`), which writes a `signal_attempts` row with `error_class` and `macro_brief_failure_reason` set to the reason. The reason is free text: `FEED_STALE` appears nowhere but `main.py:674` (grep over `src`, `alembic`, `scripts`, `frontend/src`), so no enum or check constraint constrains it.
- W13. `main.py` logs through stdlib `logging` (`main.py:6`, `:20`); `episode_emission.py` through `structlog` with stable event keys (`episode_emission.py:16`, `:31`).
- W14. The warning rule on the same metric is `value: 60, ceiling: 180, sustain: 120` (`monitoring/service.py:219-234`, D485). Same number as the gate, separate decision.
- W15. Existing test patterns to mirror: `tests/test_specialist_live_runtime.py:431-802` (unit arms on `_record_stale_feed_skip` with a recorder, plus an AST wiring test on the loop), and `tests/signals/test_episode_emission.py:338-539` (EventBus plus the `bd_session` store, asserting on the stored row and the delivered payload). `tests/episodes/test_ledger_config.py:530-565` pins the single `EpisodeEmissionService` construction site in `main.py` by AST.
- W16. Test-file wall times and baselines, measured 2026-09-26 with `python -m pytest -o "pythonpath=src ." <file> -q -p no:cacheprovider` from Git Bash: `tests/test_specialist_live_runtime.py` 40 passed, 7.7 s wall; `tests/signals/test_episode_emission.py` 42 passed, 5.3 s; `tests/episodes/test_ledger_config.py` 48 passed, 3.6 s; `tests/integration/test_nats_feed_status.py` 41 passed, 3.3 s.
- W17. The stack is down: `docker ps -a` at about 20:05Z showed every booksmart container `Exited` 23 to 24 minutes earlier (timescaledb `Exited (0)`). Not started by this run. No database query ran this run.

Established this run, against `ed356e52`:

- W18. `main` moved from `dc5db1eb` to `ed356e52` during the run with no change under `src`, `tests` or `services` (P34).
- W19. The Steps were rehearsed on a scratch copy (`git archive ed356e52 src tests pyproject.toml` into the session scratchpad `fag-sbx/`), with the exact text of each step, and gave the red and green counts the steps name (P35, P36). The mutation runner is `fag_mutants.py` beside it: 20 mutants, 20 killed, the copy restored to `14 passed` after (P37). Neither is in the repo.
- W20. `main.py` and `episode_emission.py` are CRLF on disk (P39). A multi-line anchor written with `\n` matches nothing in a byte-level replace; the first mutation run reported `ANCHOR COUNT 0` for every multi-line anchor until the runner converted them. An editor's find and replace handles it; `sed` and a naive Python replace don't.
- W21. `latency_ms` on an `EMITTED` attempt is the time inside `generate_signal`, from `start_perf` (`ai/orchestrator.py:1284`) to the EMITTED record (`:1854`). It is the lower bound of the gap between the hold check and the send (O2).
- W22. The monitoring gauge for `bridge.feed_age_seconds` is set only when the value is not None (`monitoring/service.py:765-769`, commented as deliberate for the cold start), and the registry re-flushes the last gauge value every cycle (`monitoring/registry.py:85-95`). So once the value has been a number, a later None period is persisted as the old number. This affects how O1 and O3 read history, not the gate. It is a monitoring question outside this plan; whether a restarted bridge that publishes stamp 0 actually produces such a period was not checked.
- W23. Row 1's plan (`tasks/ledger-filing-2026-09-26.md`, CONTRACT check 8 and anti-goals) touches none of this plan's four files, and it re-files FLOW_ABSORPTION and a held LEVEL_RESOLUTION only; this plan's fixture uses STOP_RUN_RECLAIM.
- W24. The M13 and M14 pricing method, which O1 copies: `public.system_metrics`, `component = 'bridge'`, `metric_name = 'feed_age_seconds'`, `instrument` the product root, maximum over the two minutes up to `generated_at` (`tasks/plan-geometry-2026-09-22.md:1756-1759`, `:1808-1815`). The monitoring service writes `instrument` as the product's `root_symbol` (`monitoring/service.py:423`, `:1133`).

Ruled out, with the reason:

- R1. Gating after `generate_signal`, just before `_persist_and_deliver_live_signal`: it would read the age a few seconds closer to the send, but W11's side effects would already have happened (an `EMITTED` attempt row, an invalidated opposing signal, a `SignalGenerated` event), so the hold would leave the store saying a signal was emitted.
- R2. Sharing the warning rule's 60 (W14) through one constant, as the tick gate shares its 120 with its alert: the two 60s were decided separately (D485's calibration, and A6's pricing on 2026-09-25), so tying them would let a retune of the alert move the gate silently.
- R3. Copying `_record_stale_feed_skip`'s break-reopen exemption (D177): at the reopen boundary the bridge age is the length of the break (about 3,600 s) and every indicator holds pre-break state, which is exactly what the gate exists to hold. The measured cost (32 of 141) applied no such exemption.
- R4. Copying its process-age grace for `None`: `None` from the bridge lasts one status interval (5 s, W3) after connect, not a tick gap, so a grace would buy at most one slot and add an exemption to pin.
- R5. A per-symbol stamp in the bridge: needs a C# change (no .NET SDK on this host; tests run in the SDK image). A single product whose ticks STOP is already held by the shipped tick gate at 120 s (W9), and a LATE feed arrives over the bridge's one main connection (`BridgeMetrics.cs:141-142`, "Gateway the main connection is currently using"), so a lag on it is a lag on all three products, which the bridge-wide stamp sees.
