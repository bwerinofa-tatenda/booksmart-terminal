# Shutdown leaves option subscriptions on the bridge (D592)

**STATUS:** DONE, proven 2026-09-28. The go came on 2026-09-26 (`tasks/operator-rulings.md`, "go to implement
the priority list", row 2 of `tasks/priority-order-2026-09-25.md`). Contract frozen at dispatch.
**PROOF (2026-09-28, the operator's permission for item 2):** the combined deploy recreated the
bridge first (created 07:05:11.96Z), so the old GC stopped with no bridge listening and proved
nothing. Once GC had subscribed its options on the new bridge (`subscribe_options_symbols` at
07:05:53Z), I recreated GC alone at 07:08:36.777Z with the command in NEXT below. `docker logs
booksmart-rithmic-bridge-1 --since 2026-09-28T07:08:36Z` shows, at 07:08:38.53Z and before the new
process started (07:08:40.46Z), 13 `unsubscribe_options_underlying` for `GCZ6` and one
`unsubscribe_options_symbols`, applied as `rithmic.option_symbols_market_data` `request 2`, `count
780`, `known 780`. The new process's first `subscribe` came at 07:08:45Z. Recorded in D592.
**LAST UPDATED (before the proof):** 2026-09-28T05:13:32Z, the proof's recreate refused to the session and handed to
the operator. GC's options subscribed at 22:00:46Z, and `up -d --dry-run` named only
`booksmart-booksmart-1`. The census before the recreate is moot, because the bridge started fresh at
16:49:02Z (the operator's R|Trader Pro test) and cleared every subscription before the open. A chain re-centre at 01:39:56Z sent `unsubscribe_options_symbols` from
the live process, which is not the stopping-process proof. The recreate was refused by the Claude
Code auto mode classifier as a production deploy, so it is the operator's (NEXT). Before that,
2026-09-27 05:55Z, deployed; the proof waits for the 22:00Z open
**DONE:** steps 1 to 3 on branch `feed-lag` (worktree
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-feed-lag`), from the Cline leg dispatched about
20:00Z: `3b4dba33` prefactor, `00cd5351` red (2 failed on the stated messages), `3ea5ad02` green.
The session re-ran them: the step 2 and step 1 files give 37 passed, and ruff on both files is
clean. Step 4: M1 to M3 each killed as the table says, reverted, green again (results in the table).
The decision row is D592, committed `f1e86cc5`. Step 5's deploy: the batch 1 deploy,
`05d97d24-dirty`, live at 05:29:01Z on 2026-09-27 (`tasks/deploy-batch-2026-09-27.md`).
**NEXT:** the operator recreates GC alone, now that its options have subscribed, with
`docker compose --env-file .env.prod -p booksmart -f docker-compose.yml -f deploy/docker-compose.caddy.yml up -d --no-deps --force-recreate booksmart`
(with `CADDY_DOMAIN=localhost`; without `--force-recreate`, compose leaves the unchanged container
alone), then find `unsubscribe_options_symbols` from the stopping process
in `docker logs booksmart-rithmic-bridge-1 --since <the recreate instant, with a Z>`. It costs
about 15 s of GC tape. Record the line here and in D592.
**DECIDED:** see Decisions. The fix is Python-only; owner-scoped bridge registries are a row with a
trigger in D592, not part of this plan. Step 3's subject runs past the hook's 50-character summary
budget, so the brief's message file uses `fix(shutdown): unsubscribe options before the client
drains`. Rows 1, 2 and 7 ship in one deploy after one batch review. The contract's full-suite check
runs once, on the merged `main` that carries all three rows, rather than on `3ea5ad02` alone: every
green commit is in that tree, and the host can't run the suite beside two legs. Step 5's census
is dropped for this deploy (2026-09-27, mine): the deploy recreated the bridge (created 05:26:49Z)
while the market was shut, so the old code's leftover subscriptions died with the old bridge
process (the new one logged `rithmic.subscriptions_cleared` at 05:26:54Z), and the new bridge's log from 05:26Z to 05:46Z holds no `subscribe` or
`subscribe_options` command at all. For the same reason, D594's recreate of the three products at
05:38Z, on the new code, isn't the proof: nothing was subscribed for their shutdown to release.
**OPEN:** none that blocks.

## CONTRACT

**FROZEN:** 2026-09-26

Deliverables:

1. A module-level `async def _disconnect_feed_stack(feed, options_feed, uoa_tap_feed, *, reason)`
   in `src/booksmart/main.py` that disconnects in the order options feed, UOA tap, futures feed,
   and that `disconnect_market_feeds` uses.
2. A module-level `async def _shutdown_market_feeds(feed, bar_feed, options_feed, uoa_tap_feed)`
   that the shutdown `finally` uses, which goes through deliverable 1.
3. `tests/test_shutdown_feed_order.py`, two small tests asserting through the commands published on
   the shared NATS client.

Checks that decide done:

- Three commits in order: prefactor (no test file touched), red (test file only, both tests
  failing for the stated reason), green (`main.py` only).
- `$env:PYTHONPATH="src"; python -m pytest tests -q` exit 0 and
  `python -m ruff check --no-cache src scripts tests` exit 0, on the green commit.
- Mutations M1 to M3 below each applied, killed by the named test, reverted.

Anti-goals:

- No change to the bridge (C#), to `BaseFeed` or `BaseOptionsFeed`, or to
  `NatsOptionsFeed._unsubscribe_active_roots`.
- No Python path to Rithmic. No new setting.
- No change to what `disconnect_market_feeds` does at the daily close beyond moving the status
  update after the disconnects (Decision 3).

## Premises

| claim | label | evidence | when |
|---|---|---|---|
| The shutdown `finally` disconnects the futures feed before the options feed | mechanism | `src/booksmart/main.py:6734` `await feed.disconnect()`, `:6740-6741` `if options_feed: await options_feed.disconnect()` | 2026-09-22 |
| The shutdown `finally` never disconnects `uoa_tap_feed` | mechanism | `main.py:6692-6749` names no `uoa_tap_feed` | 2026-09-22 |
| The options feed and the UOA tap share the futures feed's NATS client | mechanism | `main.py:6049` `options_feed._shared_nc = feed.nats_client`; `:6084` `uoa_tap_feed._shared_nc = feed.nats_client` | 2026-09-22 |
| `NatsFeed.disconnect` drains its client | mechanism | `src/booksmart/feeds/nats_feed.py:428-434` | 2026-09-22 |
| An options feed whose client is not connected sends no unsubscribe | mechanism | `src/booksmart/options/feeds/nats_options_feed.py:329` early return on `not self._nc.is_connected` | 2026-09-22 |
| `NatsOptionsFeed.disconnect` does call the unsubscribe | mechanism | `nats_options_feed.py:732` | 2026-09-22 |
| GC's analytics feed holds both a chain subscription and per-strike subscriptions on the bridge | mechanism | `nats_options_feed.py:958-971`: template-105 chain command per root, then `_sync_symbol_subscriptions` when not `trade_only` | 2026-09-22 |
| The ES/NQ UOA tap holds a chain subscription and no per-strike ones | mechanism | same lines: the tap is `trade_only=True` (`factory.py:261`), so `_sync_symbol_subscriptions` is skipped and `_bridge_symbol_subs` stays empty | 2026-09-22 |
| `disconnect_market_feeds` already uses the right order | mechanism | `main.py:6101-6121`: options, then tap, then `feed.disconnect()` | 2026-09-22 |
| The bridge keeps option subscriptions after the process that made them has gone | mechanism | `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:53-65`, registries keyed by symbol, no owner, kept across `ClearAll` | 2026-09-22 |
| The last GC recreate sent a futures unsubscribe and no options unsubscribe | measured | `docker compose -p booksmart logs --since 2026-09-22T20:20:30Z --until 2026-09-22T20:21:30Z rithmic-bridge` filtered on `unsubscribe`: one `nats.command_received` `"action": "unsubscribe", "symbol": "GCZ6"` at 20:20:41.692Z, nothing else | 2026-09-22 |
| Out-of-band GC strikes were still streaming 30 minutes after that recreate | measured | `orphan_census.py 4397.25 120 20` in the GC container at 20:51Z: 931 symbols, 342 outside the band, 238 of 969 option msg/s | 2026-09-22 |
| The GC process after the recreate runs band 120 | measured | container env `RITHMIC_STRIKE_BAND_DOLLARS=120`; log `Subscribed to 686 option symbols for GC via NATS (spot=4397.25)` at 20:21:21Z | 2026-09-22 |
| `_set_options_status` reads no feed state, so it can run after the disconnects | mechanism | `main.py:2367-2379`: reads its two arguments, `options_status` and `ws_server` only | 2026-09-22 |
| A bar feed does not share the futures feed's client, so its place in the order does not matter | mechanism | `main.py:2554` builds `RithmicBarFeed(bars_cfg, ...)`; no `_shared_nc` or `nats_client` assignment to it anywhere in `main.py` | 2026-09-22 |
| Tests already import module-level shutdown helpers from `booksmart.main` | mechanism | `tests/heatmap/test_store_wiring.py:872` `main._stop_writer`, `:949` `main._stop_sampler` | 2026-09-22 |
| `FakeNatsClient.drain` marks the client disconnected, so a fake reproduces the defect | mechanism | `tests/fakes/nats_client.py:54-55` | 2026-09-22 |
| A clean stop is the case worth fixing in Python; a crash leaks either way | mechanism | a `finally` does not run on SIGKILL; D592's gate carries the bridge-side fix | 2026-09-22 |

## Decisions

1. **One helper owns the order, both sites call it.** `disconnect_market_feeds` already has the
   right order; the shutdown path grew its own and got it wrong. A second copy with the right
   order would be the next drift.
2. **The helper keeps each disconnect in its own `try`/`except` with `logger.exception`**, as
   `disconnect_market_feeds` does now. After green this also means an exception from
   `feed.disconnect()` no longer aborts the rest of shutdown (`bot.stop()`, `scheduler.shutdown()`,
   the Postgres close), which it does today at `:6734`. That is a deliberate improvement and is
   stated in the green commit.
3. **The options status update moves after the three disconnects** in `disconnect_market_feeds`.
   It is the one ordering change in the prefactor: the WS broadcast of "paused" now follows the
   drains instead of sitting between them. `_set_options_status` reads no feed state (Premises), so
   nothing it sends changes.
4. **`_shared_nc = None` stays in the helper**, guarded by an `isinstance(options_feed,
   NatsOptionsFeed)` check for the options feed (ES and NQ run a `CboeOptionsFeed` there) and
   unconditional for the tap, which is always a `NatsOptionsFeed` (`options/feeds/factory.py:261`).
   The import is local to the helper, `from .options.feeds import NatsOptionsFeed`, matching the
   lazy import at `main.py:2805`.
5. **Tests assert through the published commands, never through private state.** Private fields are
   used only to arrange the feeds into a subscribed state.
6. **The first deploy that carries this is shut down by the OLD code**, so it leaks once more; the
   orphan census runs after that deploy.

## Steps

### Step 1, prefactor (commit 1, `main.py` only, no test file)

Add both helpers at module level, next to `_stop_sampler` (`main.py:1976`).

```python
async def _disconnect_feed_stack(feed, options_feed, uoa_tap_feed, *, reason: str) -> None:
    """Disconnect options, then the UOA tap, then the futures feed that may own their client."""
    from .options.feeds import NatsOptionsFeed

    if options_feed:
        try:
            await options_feed.disconnect()
        except Exception:
            logger.exception("Failed to disconnect options feed (%s)", reason)
        if isinstance(options_feed, NatsOptionsFeed):
            options_feed._shared_nc = None
    if uoa_tap_feed is not None:
        try:
            await uoa_tap_feed.disconnect()
        except Exception:
            logger.exception("Failed to disconnect UOA CME tap (%s)", reason)
        uoa_tap_feed._shared_nc = None
    try:
        await feed.disconnect()
    except Exception:
        logger.exception("Failed to disconnect market feed (%s)", reason)


async def _shutdown_market_feeds(feed, bar_feed, options_feed, uoa_tap_feed) -> None:
    """Shutdown's feed teardown."""
    await feed.disconnect()
    if bar_feed:
        try:
            await bar_feed.disconnect()
        except Exception:
            logger.warning("bars.shutdown_failed", exc_info=True)
    if options_feed:
        await options_feed.disconnect()
```

`_shutdown_market_feeds` in this commit is the CURRENT order, byte for byte, and ignores
`uoa_tap_feed`. That is the point of the prefactor: it moves code without fixing it.

Replace the body of `disconnect_market_feeds` (`main.py:6100-6121`) so it reads:

```python
        nonlocal market_feeds_connected
        await _disconnect_feed_stack(feed, options_feed, uoa_tap_feed, reason=reason)
        if options_feed:
            _set_options_status(
                False,
                f"Options feed paused while {product_spec.root_symbol} market is closed",
            )
        market_feeds_connected = False
```

and leave the three lines after it (`reset_market_runtime_state` comment and call, the log line)
exactly as they are.

In the `finally`, replace `main.py:6734-6741` (from `await feed.disconnect()` through
`await options_feed.disconnect()`) with:

```python
        await _shutdown_market_feeds(feed, bar_feed, options_feed, uoa_tap_feed)
```

→ verify: `$env:PYTHONPATH="src"; python -m pytest tests/heatmap/test_store_wiring.py -q`
shows 35 passed (it imports `booksmart.main` and drives its module-level shutdown helpers; 11.7 s
measured 2026-09-22), and `python -m ruff check --no-cache src/booksmart/main.py` exits 0.
Commit: `refactor(shutdown): extract the feed teardown into helpers`.

### Step 2, red (commit 2, `tests/test_shutdown_feed_order.py` only)

Small test, no marker needed (the directory default is small). Shape:

```python
import json
from datetime import datetime, timezone

from fakes.nats_client import FakeNatsClient

from booksmart import main
from booksmart.feeds.nats_feed import NatsFeed
from booksmart.options.feeds.config import RithmicOptionsConfig
from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed


def _commands(client):
    return [json.loads(p) for s, p in client.published if s == "rithmic.command"]


def _futures_feed_on(client):
    feed = NatsFeed()
    feed._nc = client
    return feed


def _subscribed_options_feed(client, **kwargs):
    options = NatsOptionsFeed(shared_nats_client=client, **kwargs)
    options._subscribed_symbols = {"OGZ6 C4400"}
    options._expiry_by_root = {"OGZ6": datetime(2026, 11, 24, tzinfo=timezone.utc)}
    return options


async def test_shutdown_unsubscribes_option_strikes_before_the_shared_client_drains():
    client = FakeNatsClient()
    options = _subscribed_options_feed(client, config=RithmicOptionsConfig())
    options._bridge_symbol_subs = {"OGZ6 C4400"}

    await main._shutdown_market_feeds(_futures_feed_on(client), None, options, None)

    actions = [c["action"] for c in _commands(client)]
    assert "unsubscribe_options_symbols" in actions, (
        f"GC shutdown left its option strikes on the bridge; commands sent: {actions}"
    )


async def test_shutdown_unsubscribes_the_uoa_tap_chain():
    client = FakeNatsClient()
    tap = _subscribed_options_feed(
        client, config=RithmicOptionsConfig(exchange="CME"), trade_only=True
    )

    await main._shutdown_market_feeds(_futures_feed_on(client), None, None, tap)

    chain_drops = [
        c for c in _commands(client) if c["action"] == "unsubscribe_options_underlying"
    ]
    assert [c["exchange"] for c in chain_drops] == ["CME"], (
        f"ES/NQ shutdown left the UOA tap's chain on the bridge; sent: {_commands(client)}"
    )
```

`fakes.nats_client` is the import form the suite already uses (`tests/test_nats_feed_front_month.py:22`);
let ruff's isort place it. Do not assert the tap's `underlying`: with no symbology passed, a
4-character root resolves the GC way (`nats_options_feed.py:282-283`), which is irrelevant here.
The arrange works because `NatsOptionsFeed._nc` is a property returning `_shared_nc or _own_nc`
(`nats_options_feed.py:222-224`), so passing the fake as `shared_nats_client` is enough.

→ verify: `$env:PYTHONPATH="src"; python -m pytest tests/test_shutdown_feed_order.py -q` shows
**2 failed**, and each failure message is the one written above (the first lists no
`unsubscribe_options_symbols`, the second shows `[] == ['CME']`). A failure for any other reason,
an import error or a constructor error, is not red: fix the test, not `main.py`. Ruff on the file
exits 0. Commit: `test(shutdown): pin option unsubscribes on a clean stop`.

### Step 3, green (commit 3, `main.py` only)

Replace the body of `_shutdown_market_feeds` with:

```python
    """Shutdown's feed teardown, in the order that lets options unsubscribe."""
    await _disconnect_feed_stack(feed, options_feed, uoa_tap_feed, reason="shutdown")
    if bar_feed:
        try:
            await bar_feed.disconnect()
        except Exception:
            logger.warning("bars.shutdown_failed", exc_info=True)
```

→ verify: the step 2 command shows **2 passed**; ruff on `main.py` exits 0. Commit:
`fix(shutdown): unsubscribe options before draining the shared client`, with a body saying an
exception from the futures feed's disconnect no longer aborts the rest of shutdown.

### Step 4, mutations (the dispatching session, not the implementer)

Each applied alone, run with the step 2 command, reverted, and recorded here:

| id | mutation | must be killed by | result, 2026-09-26 on `3ea5ad02` |
|---|---|---|---|
| M1 | in `_disconnect_feed_stack`, move the `feed.disconnect()` block first | both tests | killed: 2 failed |
| M2 | delete the `uoa_tap_feed` block from `_disconnect_feed_stack` | `test_shutdown_unsubscribes_the_uoa_tap_chain` | killed: that test failed, the other passed |
| M3 | in `_shutdown_market_feeds`, call `feed.disconnect()` before `_disconnect_feed_stack` | both tests | killed: 2 failed |

Each mutant was reverted with `git checkout` on the committed file, and the step 2 command then gave
2 passed.

Then the full gate: `$env:PYTHONPATH="src"; python -m pytest tests -q` (about 7 minutes, run in
the background) and `python -m ruff check --no-cache src scripts tests`.

### Step 5, deploy and clean up (the dispatching session)

Deploy with `scripts/deploy.ps1`. The shutdown of the containers it replaces runs the OLD code, so
run the census in each product container afterwards and clear what it finds (Decision 6). From
then on a clean stop leaves nothing; prove it once by recreating one product and checking the
bridge log for an `unsubscribe_options_symbols` from the stopping process.

## Risks / escalation

- **Implementer limits.** Every command above runs under 30 s. The full suite and the deploy are
  the dispatching session's.
- **`NatsFeed()` or `RithmicOptionsConfig()` needing an environment variable in the test.** Both
  construct from defaults; `tests/conftest.py`'s autouse `_isolate_environ` restores the
  environment. If construction fails, stop and report rather than stubbing the class.
- **STOP conditions** that could fire: none expected. The plan touches neither `BaseFeed` nor
  `BaseOptionsFeed` and adds no Rithmic path.
