# Deploy batch 2 review, 2026-09-27

```
STATUS: complete
LAST UPDATED: 2026-09-27T10:51:31Z
TOOLS: Bash live (git rev-parse printed 7afe138054a45a6fb0686ae8abbce74941c4b35c). No dotnet SDK and
       Docker was out of scope, so every claim about the C# bridge is ANALYTIC and says so where it
       is made. Python mutants were APPLIED to a scratch export of src/ at 7afe1380 (git archive),
       never to the worktree; the worktree status is still clean.
RANGE: ee22c0a5..7afe1380 (worktree booksmart-batch2, branch batch-0927b)
DONE: feed-age (512172c8), geometry-floor (1f1fa83c), ledger-filing (7afe1380), options-fixes
      (1ab199e5) read against their CONTRACTs; 5 Python mutants applied
NEXT: none after this write
```

All citations are against `7afe1380`; resolve one with `git show 7afe1380:<path>`.

## Verdict: ship after fixes

No blocker. Nothing in the batch breaks a running service, the migration is safe on the live volume,
and the live-mounted `config/` and `skills/` edits are harmless to the deployed image. The fixes
below are small and none needs a re-plan. Findings 1 and 2 concern the same thing: after deploy,
nobody could tell whether B7 (snapshot frames) actually works. Finding 1 should be fixed before
the bridge image ships, because the post-deploy read the plan relies on can't tell the two
outcomes apart without it. Findings 3 to 5 can land after the deploy.

## Findings

### 1. MAJOR: B7's bridge half has no test, so the deploy check can't tell "Rithmic never sets the flag" from "the bridge dropped it"

- **Where:** `services/rithmic-bridge/src/Rithmic/MessageRouter.cs:230`
  (`IsSnapshot = trade.HasIsSnapshot && trade.IsSnapshot,`) and
  `services/rithmic-bridge/src/Models/NormalizedTick.cs:133-134` (`[Key(26)]` on `public bool IsSnapshot`).
  The Python side reads key 26 at `src/booksmart/feeds/nats_feed.py:97`,
  `src/booksmart/options/feeds/nats_options_feed.py:50` and `src/booksmart/recorder/capture.py:496`.
- **What:** no xUnit test covers either line. Deleting line 230, or moving the field to another
  key, would pass all 276 xUnit tests and the whole Python suite. That part is ANALYTIC: I couldn't
  run `dotnet` here. It holds because no bridge test sets or reads `IsSnapshot`, and the Python
  tests build their frames by hand with key 26, so they never see the bridge's bytes.
  The plan chose this deliberately (P48; S14b at `tasks/options-fixes-b-2026-09-19.md:3646,3672`).
  Its reason was that `_publisher` is a concrete `NatsPublisher` with no interface, and **the suite
  already refutes that reason**:
  - `ConnectionGenerationTests.cs:58-62,82-90` builds a real, unconnected
    `new NatsPublisher("nats://fake:4222", metrics)`, publishes a tick, reads it back with
    `publisher.TryReadTick` and decodes the published bytes with MessagePack.
  - `MessageRouterTests.cs:22-31,36-51,447-454` already builds a `MessageRouter`, calls
    `SetPublisher` with that same fake publisher, and routes a `LastTrade` through the public
    `Route(150, trade.ToByteArray())`.
- **Why it costs something:** the plan's own open question (`options-fixes-b:5001-5003`) is whether
  Rithmic sets `is_snapshot` at all, and it answers it with the post-deploy counters. After deploy,
  a feed that never logs `Skipped option snapshot frame` means one of two things: Rithmic doesn't
  set the flag, or the bridge doesn't forward it. Without a bridge test, the second can't be ruled
  out, so that answer is unreadable. Meanwhile the duplicate whole-second prints keep reaching
  `public.options_trades` and the UOA detector, which is the defect B7 exists to remove.
- **Smallest fix:** add one xUnit fact built from the two existing patterns. Route a `LastTrade`
  with `IsSnapshot = true` through `Route(150, ...)`, drain it with `TryReadTick`, and assert two
  things: the decoded `IsSnapshot` is true, and the raw MessagePack array has `true` at index 26.
  Add a second arm with `IsSnapshot` unset and assert false. The index-26 assertion is what pins
  C# to Python's `_K_IS_SNAPSHOT = 26`. Run it in the SDK container, as AGENTS.md gives.
- **Test that pins it:** that fact. Deleting line 230 must fail it.

### 2. MINOR: the recorder's `snapshot_rows_skipped` counter can't be read by anyone

- **Where:** `src/booksmart/recorder/capture.py:114,496-498`.
- **What:** measured with `grep -n "snapshot_frames_skipped|snapshot_rows_skipped" src`. The
  counter is assigned and incremented and nothing else. It isn't logged, published or exposed by
  any status method. The feed's counter is logged at the 1st, 100th and every 1000th frame
  (`nats_options_feed.py:1746-1756`). Plan B at `:5003-5007` says to read "both counters PER
  PRODUCT" after deploy, and the recorder's half of that read can't be done on the running system.
- **Smallest fix:** log it the way the feed does, with the same 1, 100 and every-1000 cadence and a
  stable event key such as `recorder.snapshot_row_skipped`.
- **Test that pins it:** assert the log record with `caplog` in
  `tests/test_recorder_options_parse_gate.py::test_a_snapshot_frame_is_not_stored_as_a_print`.

### 3. MINOR: D603's blast-radius line understates how much more active the system becomes

- **Where:** the D603 row in `docs/work-inventory.md` (line 603), which reads "**More active only
  at GC's binade edges**, where a stop of exactly 30 ticks passes H4 instead of being refused."
- **What:** the plan says otherwise, and the plan is right. `tasks/plan-geometry-2026-09-22.md:581-587`
  says "`H4_RISK_UNDER_MIN_T1` becomes unreachable" and "**Emission count: this RAISES it.** The 11
  GC signals that H4 refused month to date (P23)". Lines `1774-1777` add that the other 17 of 28
  sit on ES and NQ in shadow. The code agrees with the plan:
  - `geometry.py` now guarantees `risk >= min_t1_ticks * tick` whenever a plan exists.
  - `emission.py:229` is the only H4 check.
  - D603's own downstream caveat (5) says H4 can't fire through the orchestrator.

  So the real change is this: about 11 GC refusals a month become enforced emissions, with a
  `min_size` stop that isn't anchored to structure. Caveat (6) already says the value-area fade
  share of these isn't measured. The operator's standing flag on anything that makes the system
  more active is meant to be read from exactly that row, and the row understates it.
- **Smallest fix:** rewrite the blast-radius clause as "More active: every plan H4 refused for
  risk under `min_t1` now emits with a wider stop (11 on GC month to date, P23; 17 more in ES/NQ
  shadow, P24), plus the binade-edge case." This is text a human reads, so the caller or the
  operator owns the wording.
- **Test that pins it:** none. This is a record, not code.

### 4. MINOR: B5's rolling-premium conviction bump on SHORT_DATED_OTM has no test

- **Where:** `src/booksmart/options/uoa/detector.py:553-557`.
- **What:** B5's CONTRACT deliverable (`options-fixes-b:229-231`) includes "plus the
  rolling-premium conviction bump `check_block_trade` already applies". Production wires the
  fetcher (`main.py:3039`, `UOADetector(config=_uoa_config, adv_fetcher=adv_fetcher)`), so the
  bump is live. **Mutant APPLIED:** I replaced line 557 (`severity = _bump_severity(severity)`)
  with `pass` and ran `tests/options`, `tests/integration/test_uoa_pipeline.py`, `tests/ai`,
  `tests/e2e/test_uoa_contract.py`, `tests/e2e/test_uoa_e2e.py` and
  `tests/test_wp10_fix_b_esnq.py`. Result: **2410 passed**, so the mutant survived. The four-level
  ladder itself is well pinned: a companion mutant that made the EXTREME cut point unreachable was
  killed by `test_short_dated_severity_ladder[7.5-EXTREME]`.
- **Also:** line 555 calls the private `self._adv_fetcher._rolling_premium_adv(...)` on another
  class. That copies the block-trade site at `:449`, so it isn't new coupling, but it does make the
  missing test more likely to matter after a rename.
- **Smallest fix:** add two arms to `tests/options/test_short_dated_severity.py`, using a stub
  fetcher whose `_rolling_premium_adv` returns a fixed baseline (a stub is legitimate here):
  - premium at exactly 5 times the baseline: one tier up (MEDIUM becomes HIGH);
  - premium just under 5 times the baseline: no bump.

  The ratio 5 is the boundary, so both arms sit on it.
- **Test that pins it:** those two arms. The line-557 mutant must fail the first.

### 5. MINOR (recorded, trigger is the calendar): the holiday table ends on 2026-12-31

- **Where:** `src/booksmart/options/trading_dte.py` counts sessions against `CME_HOLIDAYS_2026`
  only.
- **What:** measured with my scratch script `rv_dte.py`, calling `trading_dte` directly:
  2026-12-31 to 2027-01-01 returns 1, so 2027-01-01 counts as a session. From 2027 on, every
  holiday in a DTE span adds one to the count shown to the trader, and it widens the SHORT_DATED_OTM
  window (see the DE-78 note below). This is recorded as DE-79 with its trigger, so it's in the
  inventory. I list it only because the trigger is about three months out, and nothing fails
  loudly when it's crossed.
- **Smallest fix:** add the 2027 CME holidays before 2026-12-01, or make the lookup raise, or log
  once, when a span crosses the table's last year.
- **Test that pins it:** a `trading_dte` arm across 2027-01-01 that expects 0 sessions for that
  day.

## Checked and found clean

Each item is labelled measured (a command I ran), mechanism (code I read at `7afe1380`) or
ANALYTIC (reasoned about, not run).

**feed-age (512172c8), mechanism**
- `signals/feed_age_gate.py` holds above 60 s, holds when the key is present but None, and passes
  when the key is absent. That matches CONTRACT deliverables 1 to 3.
- The key string `bridge.feed_age_seconds` matches what `nats_feed.py:633` publishes.
- The loop call at `main.py:5887-5894` sits after `_record_stale_feed_skip` and before
  `get_live_specialist_bias`, as decision D5 asks.
- `episode_emission.py:279-295` runs the hold first, before the allocation lock, the count, the
  store and the send.
- The tests assert a stored row and a delivered list through a real `EventBus` and `bd_session`.
  The AST wiring tests are structural pins, justified because the loop can't be run under test.
- This change makes the system less active, never more.

**geometry-floor (1f1fa83c), mechanism**
- The anti-goal "no plan that did not exist" holds, because `min_size` is appended only beside a
  candidate at least 1 tick from entry (`geometry.py:387-448`).
- `LOCKED_PRODUCT_PARAMS` is unchanged in the range.
- `stop_floor_ticks` and `stop_source` have no reader, as D603 says.
- The `_EPS_TICKS` tolerance at `emission.py:24-26,229` still refuses a real 29-tick stop.
- The implementer's own mutation pass (10 killed, 2 equivalent) is recorded in D603. I didn't
  repeat it.

**ledger-filing P3 (7afe1380), mechanism**
- `_argues_for_the_other_side` (`ledger.py:54-67`) and `filing_side` (`:361-370`) are used by the
  runner's emission check (`runner.py:713`), so emission follows the filed side.
- Live and replay can't diverge on the phase type. The only live `EpisodeEvent` constructor
  (`episodes/base.py:153-164`) copies transitions as `str` phases, and there is no rehydrate path.
- The tests assert through the public `score()` and `emission_check`.
- The P3 gate was a tie (+0.01 against +0.01). The plan's decision 4 sends a tie to P3, and the
  code does that.

**Migration 0048 (mechanism, plus the plan's measured live probe)**
- It is a nullable `ADD COLUMN session_volume INTEGER` on `uoa_events`, and the downgrade is
  `drop_column`. It rewrites no rows.
- It runs on Timescale `2.26.1-pg16`. Plan B records a live ADD COLUMN probe on the compressed
  hypertable.
- The model matches at `models.py:668`, and the row dict writes the column.
- `deploy.ps1` migrates before it recreates, and an old image that never writes the new nullable
  column is unaffected. So the order is safe in both directions.

**Live mounts (mechanism)**
- The three templates gain `medium/high/extreme_premium_usd` under `uoa.short_dated`. The deployed
  image ignores the extra keys: `calibration.py` indexes by name, and `templates.py:160` types the
  field as `dict[str, float]`. The plan re-measured this. The new image reads the keys with
  `.get(...)` and falls back to the defaults.
- Deleting the SKEW_SHIFT sentence from the three `skills/*/options_flow.md` files is harmless on
  either image.
- No new delivery category was added, so the `_parse_delivery` crash-loop hazard doesn't apply.

**UOA activity (mechanism)**
- B5 doesn't reach Telegram. `bot.broadcast_uoa` sends to `delivery_threads["uoa"]`
  (`main.py:3583`), and none of the three profiles whitelists `uoa`, so the send-point whitelist
  suppresses it.
- B5 moves roughly half of SHORT_DATED_OTM events to LOW (plan D-B5a), and LOW never alerts
  (`signal_provider.py:140-155`). The `uoa_alerts` rows and the prompt summary get fewer, not
  more.
- B1 does widen the SHORT_DATED_OTM window across weekends: a Friday print on a Monday expiry now
  counts as DTE 1. That is recorded and corrected in DE-78 with a re-measure rule.

**B7 Python half, measured (mutants APPLIED to the scratch copy; baseline 5 passed; restored
copy byte-identical)**

| Mutant | Result |
| --- | --- |
| M1: recorder skip at `capture.py:496` becomes `if False:` | Killed by `test_a_snapshot_frame_is_not_stored_as_a_print` |
| M2: feed reads `is_snapshot = False` at `nats_options_feed.py:1704` | Killed by 2 tests |
| M3: feed's `return` at `:1756` becomes `pass` | Killed by `test_snapshot_frame_is_not_delivered_as_a_print` |

- The tests assert the stored rows and the delivered trades, which is the right seam.
- The C# side: `last_trade.proto:30` declares `is_snapshot`, and `_tick_getter` tolerates a
  shorter array from an old bridge (mechanism).

**B8 None handling (mechanism)**
- Every consumer of `volume_oi_ratio`, `pc_ratio` and `pc_trend_score` handles None:
  `serializers`, `history_api:561`, `prompt_builder`, `formatters.py:825`, and the nullable DB
  columns.

**trading_dte, measured with `rv_dte.py`**
- A naive expiry works.
- Friday 23:00Z to a Monday expiry returns 1.
- Sunday 23:00Z to Monday returns 1, and to Tuesday returns 2. This is the existing UTC-date
  behaviour, not a change in this batch.

**Refuted suspicion: the cost of `history_api` DTE, ANALYTIC**
- `history_api.py:1545-1550` now runs `trading_dte` (about 1 to 15 µs, measured) for every strike
  row before the band filter, across up to 50 snapshots.
- I first priced that at about 1 s a request. The same loop already hydrates each of those rows as
  an ORM object, which costs about as much per row, and the loop stops at the row cap. So the
  added cost is the same order as what was already there, not a new regime. Not a finding. A
  per-expiration cache would remove it if a request ever measures slow.

**Noted, not a defect:** the B6 NET GEX delta can span two pipeline intervals for up to 5 minutes
after a refresh. Its tooltip names the previous snapshot's time, so the reading stays honest.
