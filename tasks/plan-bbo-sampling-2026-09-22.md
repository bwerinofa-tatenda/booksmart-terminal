# Sample size-only futures BBO rows in the recorder (D594)

**STATUS:** IN PROGRESS. The go came on 2026-09-26 (`tasks/operator-rulings.md`, "go to implement
the priority list", row 2 of `tasks/priority-order-2026-09-25.md`). Contract frozen at dispatch.
**LAST UPDATED:** 2026-09-28T05:13:32Z, ledger 3.29's pending check passed: `min(ts)` since
2026-09-25 21:01Z is ES 22:00:02Z (86,017 rows), GC 22:00:02Z (332,011) and NQ 22:00:04Z
(1,129,376), all on 2026-09-27, after the open. Before that, 2026-09-27 05:47Z, steps 5.2 to 5.4
done; 5.5 waits for Monday's RTH
**DONE:** steps 1 to 4 on branch `feed-lag` (worktree
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-feed-lag`). Step 1 is `7a4dfba6`, from the Cline leg
dispatched 20:08Z, which stopped at 20:10Z on Cline's daily free limit partway through step 2. The
resume leg on `opencode/space-bunny-free` at `--variant max` (dispatched 20:35Z, exit 0) finished
step 2 as `a9458a39` (red: 5 failed, 45 passed and 1 failed, 35 passed, each on its own assertion)
and step 3 as `2d7b580a` (50, 36 and 2 passed). The session re-ran the three files at `2d7b580a`
with the same counts, ruff clean, and killed all eight mutants of step 4 (table below). The
decision row is D594, committed `f1e86cc5`. Step 5.1: the code shipped in the batch 1 deploy,
`05d97d24-dirty`, live at 05:29:01Z on 2026-09-27 (`tasks/deploy-batch-2026-09-27.md`). Step
5.2: the compose value is `e6e7f89c`, and the three products were recreated from it, started
05:38:17Z, restarts 0, no error in their start-up logs (their two warnings, the skipped hourly
brief and the cold seed, match the 05:27Z deploy start). Step 5.3: each process read 1000 at
05:41Z. Step 5.4: ledger 3.29, a pointer at the end of ledger 1.25, and D594's row, in the commit
that carries this line.
**NEXT:** step 5.5 once RTH has run to 16:00Z today, 2026-09-28: rows per
second per instrument for 14:00Z to 14:10Z and for 13:00Z to 16:00Z, against the same windows on
Friday 2026-09-25 (every tick), and `flush_ms_bbo_quotes` at the peak. Done at a cut of 60% or
more overall; if the flush still exceeds 1 s at the peak, D594's COPY gate fires.
**DECIDED:** see Decisions. One value, 1000 ms, for all three products; prices are never sampled.
The leg runs the two test files as two commands, since together they come to about 18 s of the
30 s cap. Rows 1, 2 and 7 ship in one deploy after one batch review. The contract's check names M1
to M7, but the step 4 table carries M8 as well; all eight run. The contract's full-suite check runs
once, on the merged `main` that carries all three rows. Step 5.1's reading at the default 0 is
dropped (2026-09-27, mine): the market is shut from the deploy to the switch, so the new image
writes no BBO row at 0 (the newest `public.bbo_quotes` row at 05:34:47Z was the Friday close,
2026-09-25 21:00:00Z, against 1.09 to 8.01 million rows per instrument in that Friday session),
and step 2's tests pin the 0 path. Switching while the market is shut puts the boundary between
two sessions, so the whole week from the 22:00Z open is sampled.
**OPEN:** none that blocks.

## CONTRACT

**FROZEN:** 2026-09-26

Deliverables:

1. A setting `recorder_bbo_size_sample_ms: int = 0` on `Settings` (env
   `RECORDER_BBO_SIZE_SAMPLE_MS`), threaded into `CaptureRecorder` as `bbo_size_sample_ms`.
2. At 0, `CaptureRecorder` writes every futures BBO row exactly as today.
3. Above 0, `CaptureRecorder` writes every BBO row whose bid or ask price differs from the
   previous row seen for that instrument at once, keeps at most the LAST size-only row per
   instrument per bucket of that many milliseconds, and writes that row when a later bucket's row
   arrives or on `disconnect()`. A price change drops the pending size-only row of its own bucket.
4. Tests in `tests/test_recorder.py` and `tests/heatmap/test_store_wiring.py` as listed in step 2.
5. After the image ships: `RECORDER_BBO_SIZE_SAMPLE_MS: "1000"` in the compose `environment:` of
   the three product services, a recreate, and the semantics boundary recorded.

Checks that decide done:

- Three code commits in order: prefactor (src only), red (tests only, the new arms failing on
  their assertions), green (src only).
- `$env:PYTHONPATH="src"; python -m pytest tests -q` exit 0 and
  `python -m ruff check --no-cache src scripts tests` exit 0, on the green commit.
- Mutations M1 to M7 below each applied, killed by the named test, reverted.
- After deliverable 5: `bbo_quotes` rows per second per instrument over a 10-minute RTH window,
  against the same window before, cut by at least 60% overall (D594 simulated 80.1%).

Anti-goals:

- No sampling of prices, of trades, of options rows, or of MBP.
- No change to `_bbo_row`, to `BatchWriter`, or to the table schema; no migration.
- No COPY path (D594's gate owns that).
- No change to `_last_bbo_bid` / `_last_bbo_ask` handling: `_infer_trade_side` reads them on every
  tick.

## Premises

| claim | label | evidence | when |
|---|---|---|---|
| `bbo_quotes` is the recorder's slowest flush at the peak | measured | `flush_ms_bbo_quotes` 53,949 ms at 14:56Z, `tasks/feed-lag-2026-09-22.md` finding 2 (query and output there) | 2026-09-22 |
| Futures BBO rows per second, 13:00 to 16:00Z: NQZ6 mean 351, p95 674, max 2,712; ESZ6 200, 449, 5,132; GCZ6 64, 158, 2,187 | measured | per-second `count(*)` over `public.bbo_quotes` grouped by instrument, D594 row | 2026-09-22 |
| Share of BBO rows that change bid or ask, 14:00 to 14:10Z: NQZ6 25.0%, ESZ6 3.4%, GCZ6 32.3% | measured | each row against the previous row for its instrument over `public.bbo_quotes`, D594 row | 2026-09-22 |
| This rule would have cut that window's rows by 80.1% (NQ 74.9%, ES 96.2%, GC 66.6%) | measured | the same window replayed, counting price-change rows plus one size-only row for every second whose last row is size-only, D594 row | 2026-09-22 |
| Each BBO row costs 97 to 143 µs of synchronous statement build and compile | measured | `bbo_compile_bench.py` (scratchpad): `pg_insert(BboQuoteModel).values(...).on_conflict_do_update(...).compile()` over 100 to 5,000 rows on the host at 20:55Z, a quiet-host floor | 2026-09-22 |
| That build runs on the product's event loop | mechanism | `recorder/batch_writer.py:440-467` builds the statement before `session.execute`, inside the flush coroutine | 2026-09-22 |
| `_bbo_row` updates `_last_bbo_bid` / `_last_bbo_ask` only for a positive price, so it cannot serve as "the previous row seen" | mechanism | `recorder/capture.py:392-395` | 2026-09-22 |
| `_bbo_row` stores an absent side as `0.0` | mechanism | `capture.py:399-400` | 2026-09-22 |
| `_infer_trade_side` reads `_last_bbo_*`, so `_bbo_row` must still run on every tick | mechanism | `capture.py:486-500` and `tests/test_recorder.py:1160-1183` | 2026-09-22 |
| The MBP path already uses this trailing-edge bucket idiom and flushes on `disconnect()` | mechanism | `capture.py:271-286`, `:312-325` | 2026-09-22 |
| A written row's timestamp is its own tick time, so the rule keeps rows in time order | mechanism | `capture.py:397`, `:510-515`; a pending row is only ever written before a later row, never after | 2026-09-22 |
| The set of seconds holding at least one row is unchanged, so coverage intervals are unaffected | mechanism | every second with a row still writes its last price change or its last size-only row; coverage splits only on a 120 s gap (`recorder/coverage.py:13`, `_SPLIT_GAP_SECONDS = 120.0`) | 2026-09-22 |
| The BBO flush dedupes on `(ts, instrument)` keeping the last row | mechanism | `batch_writer.py:410-419` | 2026-09-22 |
| Readers of `bbo_quotes` that a sample changes: `scripts/replay_absorption_offline.py` reads bid and ask only, from an export; `scripts/soak_day.py` reads `max(ts)`; monitoring lists it for hypertable size; retention prunes it | mechanism | `replay_absorption_offline.py:75-76`, `:183`, `:214`; `soak_day.py:62`; `monitoring/service.py:359-369`; `main.py:1198`. `Grep bbo_quotes|BboQuoteModel` over `src` and `scripts` finds no other reader | 2026-09-22 |
| `backfill/seeder.py` `_load_bbo_rows` has no caller | mechanism | `Grep _load_bbo_rows` over `src`, `scripts`, `tests` returns only its definition at `:727`. Pre-existing dead code, left alone | 2026-09-22 |
| The recorder the product builds has no instrument provider, so a front-month BBO tick is in scope on the root filter alone | mechanism | `capture.py:220-226`; `main.py:1925-1943` sets `instrument_root` and no provider | 2026-09-22 |
| Every other `_build_recorder_stack` caller in the tests builds its settings through `_settings`, so a defaulted keyword there covers them all | mechanism | `Grep _build_recorder_stack` over `tests`: `test_store_wiring.py:129`, `:785`, `:808`, all fed by `_settings`; `test_tape_persistence_guard.py:146` reads source order only | 2026-09-22 |
| `Settings` has no env prefix, so the field binds `RECORDER_BBO_SIZE_SAMPLE_MS` | mechanism | `config.py:443` class, `:520` `model_config` with no `env_prefix`; same shape as `recorder_mbp_enabled` at `:467` | 2026-09-22 |
| The store-wiring tests' fake settings carry only what the construction block reads, by design | mechanism | `tests/heatmap/test_store_wiring.py:48-60`, docstring "so a new read shows up as an error" | 2026-09-22 |
| NOT doing prices too: it would drop the top-of-book price path the absorption replay reads | mechanism | `replay_absorption_offline.py:75-76` | 2026-09-22 |
| NOT doing a COPY path now: it keeps every row and cuts only the per-row cost, and sampling alone removes about 80% of the rows | mechanism | the two rows above on cost and cut; D594 carries the gate | 2026-09-22 |
| Both test files run under the implementer's 30 s limit | measured | `tests/test_recorder.py` 43 passed in 7.1 s; `tests/heatmap/test_store_wiring.py` 35 passed in 11.7 s | 2026-09-22 |

## Decisions

1. **Prices are compared against the previous row SEEN, kept in a dict of its own**, holding the
   stored `(bid, ask)` pair with `0.0` for an absent side. Not `_last_bbo_bid`, which skips
   absent sides (Premises), so a one-sided quote would read as a price change forever.
2. **The first row seen for an instrument counts as a price change** and is written at once.
3. **Buckets use exact integer arithmetic on the row's timestamp**,
   `(ts - _EPOCH) // timedelta(milliseconds=N)`, not a float product, so the bucket edge is
   exact to the microsecond.
4. **Only `batch_writer.add` is gated.** `_bbo_row` runs on every tick, as today.
5. **A price change drops its own bucket's pending size-only row** rather than writing it. That is
   the rule D594 simulated at 80.1%; writing it too would add up to one row per price change.
6. **One value, 1000, for all three products**, so research sees one semantics boundary.
7. **The setting is staged after the image**: at 0 the image changes nothing, so the deploy and
   the switch are separate, and reverting is deleting three compose lines and recreating.
8. **A pending row can wait through a quiet market** until that instrument's next BBO row or
   `disconnect()`, the same as MBP today. A crash loses it, also the same as MBP.

## Steps

### Step 1, prefactor (commit 1, src only)

In `src/booksmart/config.py`, after `recorder_mbp_enabled: bool = False` (`:467`), add:

```python
    # D594: 0 writes every futures BBO row; above 0, size-only rows keep the last per bucket.
    recorder_bbo_size_sample_ms: int = 0
```

In `src/booksmart/recorder/capture.py`, add `bbo_size_sample_ms: int = 0,` to the keyword-only
parameters after `mbp_enabled: bool = False,` (`:56`), and after
`self._mbp_enabled = bool(mbp_enabled)` (`:68`) add:

```python
        self._bbo_size_sample_ms = int(bbo_size_sample_ms)
```

Nothing reads either yet. Also extract the two BBO write lines of `_on_bbo_message` (`:306-307`)
into a method next to `_emit_mbp_row` (`:478`):

```python
    def _emit_bbo_row(self, row: dict) -> None:
        if self._batch_writer.add("bbo_quotes", row):
            self._record_coverage("bbo", row["instrument"], row["ts"])
```

and call `self._emit_bbo_row(row)` in their place.

→ verify: `$env:PYTHONPATH="src"; python -m pytest tests/test_recorder.py tests/heatmap/test_store_wiring.py -q`
shows 78 passed, and `python -m ruff check --no-cache src/booksmart/config.py src/booksmart/recorder/capture.py`
exits 0. Commit: `refactor(recorder): add an inert BBO sample setting`.

### Step 2, red (commit 2, tests only)

**In `tests/test_recorder.py`**, after `test_bbo_decode_updates_context_for_trade_inference`, add
two helpers and seven tests. The helpers:

```python
def _bbo_msg(at_us, bid, bid_size, *, ask=2401.0, ask_size=12, symbol="GCM6"):
    tick = _tick()
    tick[_K_TYPE] = _TICK_BBO
    tick[_K_SYMBOL] = symbol
    tick[_K_SSBOE] = 1_700_000_000 + at_us // 1_000_000
    tick[_K_USECS] = at_us % 1_000_000
    tick[_K_BID_PRICE] = bid
    tick[_K_BID_SIZE] = bid_size
    tick[_K_ASK_PRICE] = ask
    tick[_K_ASK_SIZE] = ask_size
    return _FakeMsg(f"rithmic.bbo.{symbol}.COMEX", _pack(tick))


def _bbo_written(writer) -> list[tuple[str, float, int, int]]:
    return [
        (row["instrument"], row["bid"], row["bid_size"], row["ask_size"])
        for table_key, row in writer.rows
        if table_key == "bbo_quotes"
    ]
```

`at_us` is microseconds after 1,700,000,000 s. Each test sends its messages with
`await recorder._on_bbo_message(_bbo_msg(...))`, in the order listed. The tests, each building
`recorder = CaptureRecorder(writer, "nats://test:4222", bbo_size_sample_ms=1000)` with
`writer = _FakeWriter()` unless stated. Expected lists are literals, exactly as written here:

1. `test_bbo_sampling_off_writes_every_row` (the control). Build with `_recorder(writer)`, no
   kwarg. Send `_bbo_msg(100_000, 2399.0, 10)`, `_bbo_msg(400_000, 2399.0, 11)`,
   `_bbo_msg(800_000, 2399.0, 13)`. Before any `disconnect()`, assert `_bbo_written(writer) ==
   [("GCM6", 2399.0, 10, 12), ("GCM6", 2399.0, 11, 12), ("GCM6", 2399.0, 13, 12)]`.
2. `test_bbo_sampling_keeps_the_last_size_only_row_of_each_second`. The same three messages, then
   `await recorder.disconnect()`. Assert
   `[("GCM6", 2399.0, 10, 12), ("GCM6", 2399.0, 13, 12)]`.
3. `test_bbo_price_change_is_written_at_once_and_drops_the_pending_size_row`. Send
   `_bbo_msg(100_000, 2399.0, 10)`, `_bbo_msg(300_000, 2399.0, 14)`,
   `_bbo_msg(600_000, 2399.1, 15)`. BEFORE `disconnect()`, assert
   `[("GCM6", 2399.0, 10, 12), ("GCM6", 2399.1, 15, 12)]`. Then `await recorder.disconnect()` and
   assert the same list again.
4. `test_bbo_pending_size_row_is_written_when_its_bucket_ends`. Send
   `_bbo_msg(100_000, 2399.0, 10)`, `_bbo_msg(999_999, 2399.0, 16)`,
   `_bbo_msg(1_000_000, 2399.0, 17)`. Before `disconnect()`, assert
   `[("GCM6", 2399.0, 10, 12), ("GCM6", 2399.0, 16, 12)]`. The last two messages sit either side
   of the bucket edge on purpose.
5. `test_bbo_sampling_is_per_instrument`. Send `_bbo_msg(100_000, 2399.0, 10)`,
   `_bbo_msg(150_000, 2410.0, 20, ask=2411.0, symbol="GCQ6")`, `_bbo_msg(300_000, 2399.0, 11)`,
   `_bbo_msg(350_000, 2410.0, 21, ask=2411.0, symbol="GCQ6")`. Before `disconnect()`, assert
   `sorted(_bbo_written(writer)) == [("GCM6", 2399.0, 10, 12), ("GCQ6", 2410.0, 20, 12)]`. After
   `await recorder.disconnect()`, assert `sorted(...)` equals
   `[("GCM6", 2399.0, 10, 12), ("GCM6", 2399.0, 11, 12), ("GCQ6", 2410.0, 20, 12), ("GCQ6", 2410.0, 21, 12)]`.
6. `test_bbo_one_sided_quote_compares_against_the_previous_row`. Send
   `_bbo_msg(100_000, 2399.0, 10)`, `_bbo_msg(200_000, 0.0, 0, ask_size=13)`,
   `_bbo_msg(300_000, 0.0, 0, ask_size=18)`. Before `disconnect()`, assert
   `[("GCM6", 2399.0, 10, 12), ("GCM6", 0.0, 0, 13)]`.
7. `test_bbo_sample_setting_binds_its_env_name_and_defaults_off(monkeypatch, tmp_path)`. With
   `monkeypatch.chdir(tmp_path)` (keeps the repo's `.env` out, as `test_store_wiring.py:624` does)
   and `monkeypatch.delenv("RECORDER_BBO_SIZE_SAMPLE_MS", raising=False)`, assert
   `Settings().recorder_bbo_size_sample_ms == 0`; then `monkeypatch.setenv(..., "1000")` and assert
   `Settings().recorder_bbo_size_sample_ms == 1000`. Import `Settings` from `booksmart.config`.

Each assertion carries a message naming what was expected and what was written, for example
`f"size-only rows in one second should collapse to the last; wrote {_bbo_written(writer)}"`.

**In `tests/heatmap/test_store_wiring.py`**, give `_settings` a keyword
`recorder_bbo_size_sample_ms: int = 0` and pass it into the namespace (an arrange change the
file's own docstring asks for). Add one test:

```python
async def test_recorder_samples_bbo_at_the_configured_interval() -> None:
    stack = _build(
        _settings(
            recorder_enabled=True,
            heatmap_store_enabled=False,
            recorder_bbo_size_sample_ms=1000,
        ),
        _session_factory(_RecordingSession()),
    )
    for usecs, bid_size in ((100_000, 10), (400_000, 11), (800_000, 13)):
        tick = [0] * 25
        tick[_K_TYPE] = _TICK_BBO
        tick[_K_SYMBOL] = "GCZ6"
        tick[_K_SSBOE] = 1_700_000_000
        tick[_K_USECS] = usecs
        tick[_K_BID_PRICE] = 4400.0
        tick[_K_BID_SIZE] = bid_size
        tick[_K_ASK_PRICE] = 4400.1
        tick[_K_ASK_SIZE] = 5
        msg = SimpleNamespace(subject="rithmic.bbo.GCZ6.COMEX", data=msgpack.packb(tick))
        await stack.capture_recorder._on_bbo_message(msg)

    depth = stack.batch_writer.queue_depths["bbo_quotes"]
    assert depth == 1, f"the setting did not reach the recorder: {depth} BBO rows queued, want 1"
```

with `import msgpack` and the `_K_*` / `_TICK_BBO` names imported from `booksmart.feeds.nats_feed`.

→ verify: `$env:PYTHONPATH="src"; python -m pytest tests/test_recorder.py tests/heatmap/test_store_wiring.py -q`
shows exactly **six failed**: tests 2 to 6 and the wiring test, each on its assertion (rows
written every tick; queue depth 3). Tests 1 and 7 pass. A failure on anything else, an import or
a `TypeError`, is not red: fix the test. Ruff on both files exits 0. Commit:
`test(recorder): pin one-per-second sampling of size-only BBO rows`.

### Step 3, green (commit 3, src only)

In `capture.py`: import `timedelta` beside `date, datetime, timezone`, and add a module constant
`_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)`. In `__init__`, beside `_pending_mbp`:

```python
        self._bbo_prices_seen: dict[str, tuple[float, float]] = {}
        self._pending_bbo: dict[str, tuple[int, dict]] = {}
```

In `_on_bbo_message`, replace `self._emit_bbo_row(row)` with:

```python
            if self._bbo_size_sample_ms > 0:
                self._sample_bbo_row(row)
            else:
                self._emit_bbo_row(row)
```

Add, next to `flush_pending_mbp`:

```python
    def flush_pending_bbo(self) -> None:
        pending = list(self._pending_bbo.values())
        self._pending_bbo.clear()
        for _bucket, row in pending:
            self._emit_bbo_row(row)

    def _sample_bbo_row(self, row: dict) -> None:
        """D594: a price change goes out at once; size-only rows keep the last per bucket."""
        instrument = row["instrument"]
        bucket = (row["ts"] - _EPOCH) // timedelta(milliseconds=self._bbo_size_sample_ms)
        pending = self._pending_bbo.get(instrument)
        if pending is not None and pending[0] != bucket:
            self._emit_bbo_row(self._pending_bbo.pop(instrument)[1])
        prices = (row["bid"], row["ask"])
        if self._bbo_prices_seen.get(instrument) != prices:
            self._bbo_prices_seen[instrument] = prices
            self._pending_bbo.pop(instrument, None)
            self._emit_bbo_row(row)
        else:
            self._pending_bbo[instrument] = (bucket, row)
```

In `disconnect()`, add `self.flush_pending_bbo()` on the line after `self.flush_pending_mbp()`.

In `src/booksmart/main.py`'s `CaptureRecorder(` call (`:1925-1943`), add
`bbo_size_sample_ms=settings.recorder_bbo_size_sample_ms,` after `mbp_enabled=...`.

→ verify: the step 2 command shows all passed; ruff on the three source files exits 0. Commit:
`feat(recorder): sample size-only BBO rows once per bucket`.

### Step 4, mutations (the dispatching session, not the implementer)

Each applied alone, run with the step 2 command, reverted, and recorded here:

| id | mutation | must be killed by | result, 2026-09-26 on `2d7b580a` |
|---|---|---|---|
| M1 | treat every row as a price change (`if True:`), the red state restored | tests 2 to 6 | killed: tests 2 to 6 and the wiring test, 5 and 1 failed |
| M2 | read an absent side as unchanged, the realistic slip given how `_bbo_row` keeps `_last_bbo_*`: `seen = self._bbo_prices_seen.get(instrument, (0.0, 0.0))`, then `prices = (row["bid"] or seen[0], row["ask"] or seen[1])` | test 6 only | killed: test 6 only |
| M3 | key `_pending_bbo` and `_bbo_prices_seen` by a constant instead of `instrument` | test 5 only | killed: test 5 only |
| M4 | delete `self.flush_pending_bbo()` from `disconnect()` | tests 2 and 5 | killed: tests 2 and 5 |
| M5 | bucket from `int(row["ts"].timestamp() * 1000 + 1) // self._bbo_size_sample_ms` | test 4 only | killed: test 4 only |
| M6 | default `bbo_size_sample_ms: int = 1000` in `CaptureRecorder` | test 1 | killed: test 1 only |
| M7 | delete the `bbo_size_sample_ms=` line from `main.py` | the wiring test only | killed: the wiring test only |
| M8 | default `recorder_bbo_size_sample_ms: int = 1000` in `Settings` | test 7 only | killed: test 7 only |

Each mutant was applied by an exact-match substitution that had to match once, the file hash was
checked changed before the run, and the original bytes were written back and their hash checked
after (runner `d594_mutants.py` in the session scratchpad). The unmutated baseline in the same run
was 50, 36 and 2 passed; the worktree was clean after, and ruff on the five files exits 0.

Then the full gate: `$env:PYTHONPATH="src"; python -m pytest tests -q` (about 7 minutes, in the
background) and `python -m ruff check --no-cache src scripts tests`.

### Step 5, ship and switch on (the dispatching session)

1. Deploy with `scripts/deploy.ps1`. At the default 0 nothing changes; confirm with one
   `bbo_quotes` rows-per-second reading.
2. Add `RECORDER_BBO_SIZE_SAMPLE_MS: "1000"` to the compose `environment:` of `booksmart`,
   `booksmart-es` and `booksmart-nq`, each with a one-line comment citing D594 and saying that
   deleting the line and recreating restores every-tick capture. Recreate the three with
   `docker compose --env-file .env.prod -p booksmart -f docker-compose.yml -f deploy/docker-compose.caddy.yml up -d --no-deps booksmart booksmart-es booksmart-nq`.
   Both `-f` files are required: the overlay sets `WS_HOST=0.0.0.0` on `booksmart`.
3. Confirm inside each container that the process holds 1000 (`Settings().recorder_bbo_size_sample_ms`
   through `docker compose exec`, filtered to that one field).
4. Record the recreate instant as the semantics boundary in `docs/market-dynamics-ledger.md` and
   in D594.
5. At the next RTH window, measure rows per second and `flush_ms_bbo_quotes` against the same
   window before (the done check above). If `flush_ms_bbo_quotes` still exceeds 1 s at the peak,
   D594's COPY gate fires.

## Risks / escalation

- **Research continuity.** Any study that counts BBO size changes must split at the boundary.
  The ledger entry is what makes that findable.
- **Implementer limits.** Every command in steps 1 to 3 runs under 30 s (Premises). The full
  suite, the deploy and the compose edit are the dispatching session's.
- **The compose edit is a staged deploy** that fires on recreate; do it in the same session as
  step 5.2's recreate, never left in the working tree.
- **STOP conditions** that could fire: none expected.
