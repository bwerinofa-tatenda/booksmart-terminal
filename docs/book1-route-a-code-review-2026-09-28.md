# BOOK-1 route A (FAILED_AUCTION, D616) code review, 2026-09-28

```
STATUS: complete
LAST UPDATED: 2026-09-28T07:32:46Z
TOOLS: Bash dead (`git rev-parse HEAD` returned empty, exit 0). PowerShell live: it printed c2a95d19fb2ccd027d048cfbf2691e20060751b5, and every command below ran in PowerShell. Claims marked "analytic" were reasoned from code and not executed.
RANGE: 137879f3..c2a95d19 in C:\Users\Tatenda Bwerinofa\Projects\booksmart-failed-auction (branch failed-auction). Every file:line citation is against c2a95d19.
DONE: read the plan's CONTRACT, Decisions and Anti-goals. Read the production diff (137879f3..2fe96006), the merge resolution, and the five test files. Ran the five route A test files (163 passed). Ran two applied probes and four applied mutants on a scratch export of c2a95d19. Ran the anti-goal checks C10 and C11. Wrote findings F1 to F5, the refuted suspicions, and the verdict.
NEXT: none. The caller reads the verdict at the end.
```

Scope: the files the range changes, plus their direct callers and callees (the runner's `on_trade` and `_close_minute`, `BarRepository.load_range` and `latest_epoch`, the session monitor, and `_on_instrument_change`). I did not run the full suite; the caller runs it (`<scratchpad>\fa-gate.log`).

Evidence base:
- `PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction.py tests/episodes/test_failed_auction_runner.py tests/test_session_references.py tests/test_main_failed_auction_install.py tests/episodes/test_ledger_config.py -q -p no:cacheprovider` printed `163 passed in 5.01s`, which is 82 + 7 + 15 + 8 + 51 and matches checks C1 to C5.
- The mutants ran on a `git archive c2a95d19` export in the session scratchpad (`fa-mut/`, driven by `fa_mutate.py`), so the worktree was never touched. The harness is proven: mutant MA2 (the runner's `open` read from the close) failed `test_a_roll_resolves_a_probe_in_flight_on_the_retired_contract`, so the export's `src` is the code being imported.

## Findings, ranked by cost if shipped

### F1 (major, does not block on its own, fix before the deploy). A failed bar read installs an empty reference set and marks the phase as done

- `src/booksmart/indicators/liquidity/historical_levels.py:269-297` (`session_references`), `src/booksmart/feeds/bars/repository.py:209-215` (`load_range` catches every exception, logs `bars.load_range_failed` and returns `[]`), and `src/booksmart/main.py:270-285` (`_install_session_references`).
- **Mechanism.** The readiness read runs only while `now < boundary + 600 s` (`:269`). Past that window there is no readiness read: every restart in mid-phase, and every install that is still retrying at ten minutes, goes straight to `load_range`. If the database errors, `load_range` returns `[]`, `live_references` returns `[]`, and `session_references` returns `[]` instead of `None`. The install then calls `runner.set_references([])`. That abandons every tracked reference, and any probe in flight files INVALIDATED (-0.05 on its side). The install also returns the phase as installed, so the 30 s tick never retries. FAILED_AUCTION stays dark until the next phase, which can be up to 15.5 h for the cash-open phase. The only log line is the repository's generic `bars.load_range_failed`. Nothing says that FAILED_AUCTION now holds zero references.
- **Applied** (`fa_empty_load.py`, run against the worktree with `PYTHONPATH=src`). The repository's `load_range` returns `[]` and its `latest_epoch` returns `None`, with `now` at Friday 11:00 ET. A probe on a `prior_day_high` of 100.0 opens on the 10:59 bar:
  ```
  session_references returned: []
  installed phase: (datetime.date(2026, 9, 25), True)
  events filed by the install: [('FAILED_AUCTION', <EpisodeVerdict.INVALIDATED: 'INVALIDATED'>, datetime.datetime(2026, 9, 25, 15, 0, tzinfo=datetime.timezone.utc))]
  references still tracked: 0
  next bar reclaim events: []
  ```
  The 11:00 reclaim that should have PROMOTED files nothing, and the probe is on record as INVALIDATED.
- **Failure scenario.** Timescale blips (a restart, a connection-pool failure, a long vacuum lock) while a product restarts in mid-session, or at a phase install that runs ten minutes or more after its boundary. For the rest of the phase the product files no FAILED_AUCTION rows and no FAILED_AUCTION weight, and the missing rows can't be told apart from a quiet market.
- **Fix.** In `session_references`, return `None` when `bars` is empty, because an empty read is the repository's only error signal. A new contract with no stored bars then retries every 30 s, which is harmless: it is one indexed query, and before the fix the coverage checks would have left it with no references anyway.
- **Pinning test.** In `tests/test_session_references.py`, `_TapeRepo({})` (a repository with no bars for `GCZ6`) with `now = _et(_FRIDAY, 9, 40)`, which is past the fallback, must return `None`. At c2a95d19 it returns `[]` (applied above).

### F2 (minor, does not block). The session's last minute never reaches the references it belongs to when the install lands before the next print; on a Friday that always happens

- `src/booksmart/episodes/runner.py:313-324` (`set_references`) and `:546-558` (a minute closes only when a print from a later minute arrives), with `src/booksmart/episodes/detectors/failed_auction.py:98-102` (a reference missing from the incoming set is abandoned at once).
- **Mechanism.** The minute from 16:59 to 17:00 ET closes only when the next print arrives. At the 18:00 ET install of the next day's references, the day's references are abandoned before the runner has closed the 16:59 bar, so that bar goes only to the new references, and to those it is a bar before their span. A reclaim or a hammer in the 16:59 bar is lost. On Friday the next print is Sunday 18:00, so the (Sat, False) install at Friday 18:00 always wins that race. On a weekday the install has to beat the 18:00 reopen's first print, which is rare (analytic: the tick lands anywhere in a 30 s cycle, and the first print usually comes within about a second).
- **Applied** (`fa_friday_close.py`, against the worktree). A probe on a Friday `prior_day_high` of 100.5 closes outside at 16:58 and closes back inside at 16:59:
  ```
  no install before the Sunday print: [('PROMOTED', 'Fri 16:58', 'Fri 17:00')]
  install at Fri 18:00 (as the 30 s monitor does): [('INVALIDATED', 'Fri 16:58', 'Fri 16:59')]
  ```
  The census, which runs over stored bars, counts the first line. The live detector files the second.
- **Cost.** A mislabelled research row and -0.05 of weight that decays over the weekend, a few times a year. No card is at stake, because the market closes a minute later.
- **Fix, if wanted.** In `FailedAuctionDetector.set_references`, keep a missing key whose `live_until` is at or before `at` (its span is over) until the next `on_bar`, which resolves it through the deadline, and drop it then. Test: the `fa_friday_close.py` sequence as a runner test, asserting the PROMOTED row at Friday 17:00. Otherwise, file it as a work-inventory row with that test as its trigger.

### F3 (minor, does not block). Nothing pins the guard that keeps an install failure from ending the session monitor, and the three AST tests pin names rather than behaviour

- Guard: `src/booksmart/main.py:6062-6070`. Tests: `tests/test_main_failed_auction_install.py:94-124`.
- **Applied mutant MB.** Removing the `try`/`except` around the install call, so that any exception ends `session_monitor` (plan Premise 38), left `tests/test_main_failed_auction_install.py` at `8 passed`. The three AST arms check that a name is assigned, called, or declared `nonlocal`. They still pass when the guard is removed or the call is unreachable, and they fail on a pure rename of `failed_auction_phase`. That is a change detector (global CLAUDE.md §12). The guard is present and correct at c2a95d19, so this is a test-strength finding, not a live defect. It matters because the loop it protects also drives the session CVD resets, the recap, the hilo recompute and, since the merge, the candle refresh.
- **Fix.** Move the `try`/`except` into `_install_session_references`, the way `_refresh_candles` (`main.py:288-295`) holds its own, so that it returns `installed` and logs `failed_auction.install_failed` on an exception. Pin it with a module-level test: a `_Provider` whose `session_references` raises must return `installed` unchanged. The AST arm for the call site can then stay as the only structural pin.

### F4 (minor, does not block). A successful install logs nothing, so an armed detector and a dark one look the same

- `src/booksmart/main.py:270-285`. There is no log line with the phase, the reference count or the reference names.
- **Failure scenario.** After F1, a thin store, or a roll (which is dark by design, D9), the operator has no instrument to tell "FAILED_AUCTION holds 8 references and nothing probed" from "it holds 0". AGENTS.md says an absence is not a finding unless the healthy case can be stated, and at present the healthy case is not observable.
- **Fix.** One `logger.info("failed_auction.installed", instrument=..., phase=..., references=[r.name for r in refs])` on the path that returns the new phase. It needs no test beyond F3's, or at most a `caplog` arm.

### F5 (minor, taste). Two runner inputs reach no test

- **Applied mutant MF.** `set_references(refs, at=at)` in place of `at=self._close_at or at` (`runner.py:321`) left `test_failed_auction_runner.py` at `7 passed`. The abandon stamp's event-not-clock rule (D8) is unpinned at the runner seam. In practice it matters only for a mid-phase price change, because a probe abandoned at a phase change is past its deadline either way (analytic).
- **Applied mutant MA.** Keeping the previous minute's open instead of resetting it (`runner.py:558`) left 89 tests passing. I read this mutant as **equivalent**, not as a gap: the detector reads `bar.open` only for the first bar a reference ever sees (`failed_auction.py:139-140`), and that bar is either the first minute after the process started or after a roll, which the `open_minute is None` branch (`:552-554`) sets correctly, or a buffered bar older than the span, where the open is not read. This is analytic. No action.

## Suspicions checked and refuted

- **An exception in the detector reaching the tick path.** `on_bar` runs inside `on_trade` through `_close_minute` (`runner.py:641-655`). `resolve` raises only on a second resolve or a backwards stamp (`episodes/base.py:175-190`). Every resolve in `_step` removes the probe or the tracked key in the same branch, the INVALIDATED stamp is `deadline >= opened_at`, and PROMOTED is `closed_at > opened_at`. `Ref` stamps come from `_et`, which is timezone-aware, and so does `ClosedBar.at`. The detector is also the last call in `_close_minute`, so even an escape could not cost the other five detectors their bar. This is analytic. The install runs in the session-monitor task, not in the tick path.
- **The merge.** `git diff --stat cc17e1f6 c2a95d19` prints exactly the same 15 files and `1458 insertions(+), 237 deletions(-)` as `137879f3..2fe96006`, so the merged tree is main plus route A with nothing lost or added. In `main.py`, both helpers are kept (`:270-285`, `:288-295`), `failed_auction_phase` and `candle_reader` are both declared (`:2737-2738`), the roll repoints both (`:2824`, `:2831-2832`), and the monitor calls the guarded install and then `_refresh_candles`, which never raises (`:6062-6072`). Neither can stop the other through an exception. A caveat (analytic): an `await` that never returns in either one stalls the whole loop. That is the same exposure the hilo recompute already had, and it is not new in kind.
- **A roll during the install.** `episode_runner.reset(new_sym)`, `failed_auction_phase = None` and `repoint` run with no `await` between them (`main.py:2823-2829`). An install that is waiting on the provider during a roll sees `runner.instrument` change and returns its stale `installed`, which can never equal the current phase, so the next tick recomputes. The provider reads `_instrument` once on entry (`historical_levels.py:265`, pinned by `test_one_computation_reads_one_contract_through_a_roll`). This is analytic, plus the pinned M34.
- **The (day, False) to (day, True) change re-arming a retired reference.** The six references that the two phases share have the same `live_from` (`session_references.py:184-185`). The overnight pair has `live_from = cash_open` (`:207`), so it never merges with them, and the merged names and keys stay stable across the cash open. A retired key stays retired (`failed_auction.py:103-106`). This is analytic.
- **The ES/NQ halt against GC's pit window.** ES and NQ carry `extra_breaks=((16:15, 16:30),)` (`products/es.py:77`, `nq.py:75`). That enters only `expected_open_minutes`, which the census used unchanged (the P1a move is verbatim: the diff deletes and re-adds identical lines). The phase boundaries are ET wall times shared by all three products, and the readiness minute before 18:00 is 16:59 for all three. GC's is pinned by `test_the_last_open_minute_skips_the_daily_break_and_the_weekend`; ES and NQ are analytic. GC swaps the RTH pair for the pit pair, and ES keeps the RTH pair (both pinned).
- **The weekend.** Installs fire at Friday 18:00, Saturday 09:30, Saturday 18:00 and Sunday 09:30 for trading days with no tape, which is harmless. The Sunday 18:00 install of (Mon, False) is ready on Friday's 16:59 bar. The only weekend cost is F2.
- **A restart before the store is ready.** Inside the 600 s window, `latest_epoch` returning `None` (which is also its database-error result) gives `None` and a retry. Past the window, see F1.
- **The anti-goals.** C10: `git grep -n -e signal_capture -e tape_coverage c2a95d19 -- scripts/failed_auction_census.py` printed nothing, exit 1. C11: the diff over `config skills alembic frontend deploy`, the compose files, the `Dockerfile`, `tests/episodes/test_episode_runner.py`, `src/booksmart/signals`, `src/booksmart/telegram` and `src/booksmart/core` printed nothing, exit 0. `candidates()`, `refresh()`, `compute()` and `repoint()` are untouched; the `historical_levels.py` diff adds imports and one method, and that method writes no attribute of the provider. Building the provider without reading `hilo_enabled` changes nothing live, because all three templates set `hilo_enabled: true` (`gc-default.yaml:57`, `es-draft.yaml:60`, `nq-draft.yaml:60`). No other type-keyed map in `src` needed the new type: a grep for `"LEVEL_RESOLUTION"` finds only `ledger.py`.
- **Structure-pinning in the detector and runner tests.** There is none worth raising. Both files assert through returned `EpisodeEvent`s and through the rows the spy writer received (`pattern_episodes`, `ledger_gate_decisions`), which is the seam a user observes. The parity arm runs the census's own `probe_events`.

## Verdict

**Ship after fixes.** F1 is the one to fix before the deploy: two lines plus one test, and without the fix a database blip at the wrong moment silently turns the new type off for up to a session and files false INVALIDATED rows. F3 and F4 are cheap and belong in the same fix leg, because together they make both the guard and the armed state observable. F2 and F5 can go into work-inventory rows with the tests named above as their triggers. Nothing I found contradicts the frozen CONTRACT or the anti-goals.
