# Feed latency regression: trade-only taps subscribe per-symbol BBO

Written 2026-09-14 on Fable at xhigh as the investigation and the handoff. Implementation runs on
the session's next model (Opus 5 at xhigh), which dispatches the code to GLM via Cline per the
2026-09-12 ruling. The investigation transcript is the chat; the numbers that matter are below.

## CONTRACT

Deliverables:
1. The live mitigation applied and measured (step 1).
2. A red test then a one-line guard so a trade-only `NatsOptionsFeed` sends no
   `subscribe_options_symbols` (step 2), committed red then green, mutation matrix recorded.
3. The fix in production via the peer's c5 deploy, with the four acceptance numbers read (step 3).
4. `tasks/feed-latency-runbook.md` plus `scripts/nats_rate_probe.py` and
   `scripts/cme_option_bbo_unsub.py` promoted from the scratchpad (step 4).
5. A follow-up task file for lever 6, bridge auto-reconnect on sustained backlog (step 5). A plan,
   not code.
6. The record: a `Dnnn` row, the stale line in `tasks/options-strike-trim-impl-report.md` §3, the
   vendor thread state (step 6).

Checks that decide done:
- `PYTHONPATH=src python -m pytest tests -q` green and `python -m ruff check --no-cache src scripts tests` clean.
- After the recreate, `scripts/nats_rate_probe.py 12` shows `rithmic.options.bbo.CME` at 0/s and
  `rithmic.options.bbo.COMEX` as the only option BBO class.
- One NY session (13:30-16:00Z) with every `bridge.feed_age_seconds` sample under 60 s.

Anti-goals: no `BaseFeed`/`BaseOptionsFeed` edit, no bridge (C#) change, no Rithmic path in
Python, no change to the GC band or the chain bits, no bridge container restart while the
mitigation is the only thing holding the traffic down (it reverts it, see step 1).

**FROZEN:** 2026-09-14

## STATUS

- **STATUS:** DEPLOYED 2026-09-14T16:37Z (image 16:34:44Z, HEAD `af81482a`). Acceptance 1 and 2
  met at 16:37:49Z: 3,770 msg/s, zero CME option BBO, futures lag p50 0.7 s, bridge per-symbol
  subscribe 1,280 COMEX only. The mitigation took effect on NATS at 16:34Z as predicted. D570.
- **LAST UPDATED:** 2026-09-14T16:40Z (Opus 5)
- **REMAINING:** acceptance 3 (one full NY session with feed_age under 60 s; read 2026-09-15
  13:30-16:00Z) and 4 (ES/NQ rows in `booksmart_data.uoa_alerts` after 16:37Z); step 5 lever 6
  plan; the stale "not deployed" line in `tasks/options-strike-trim-impl-report.md` §3. Deploy
  needed `$env:CADDY_DOMAIN` from the live caddy container first.
- **DONE:**
  - Step 1: 3,663 CME option symbols unsubscribed 16:08:56-16:09:03Z, bridge `known` = `count` on
    all 8 batches. The c5 deploy had recreated the stack at 15:54Z, so the count is from the new
    stack (3,127 was pre-recreate). Effect on NATS lags by the sender backlog (lag 959 s at 16:20Z).
  - Step 2: red `0190e7e5`, green `63bfa5e1` (GLM leg in a worktree, cherry-picked). Red verified
    (1 failed, 9 passed, first assert). Mutants: guard deleted, killed by the new test; guard
    inverted, killed by the new test plus 4 band tests; chain loop skipped for trade-only, killed
    by the new test's second assert plus the sprint 2049 test. Worktree gates: 8,194 passed,
    1 skipped, ruff clean.
  - Step 4: runbook and both scripts, `dda70267`.
- **NEXT:** read `nats_rate_probe.py 12` after ~16:35Z to confirm CME option BBO is gone; then the
  one redeploy once c5 reports done (7b, 75, 9d done; 9d's fade merge `0afe7886` ships too). After
  it: step 3's four acceptance checks.
- **DECIDED (operator, 2026-09-14):** apply the mitigation now; code fix on GLM via Cline; vendor
  thread is not worth reopening (their reply was a probing question). The ride-c5 route died when
  c5 deployed at 15:54Z without the fix; at ~16:10Z the operator ruled weekly usage at 99%,
  mission-critical work only, every session told, and ONE redeploy once all live work is done.
  Deliverable 3's "via the peer's c5 deploy" therefore reads "via that one redeploy"; the frozen
  block is left as written.
- **OPEN:** whether the GC band at 200 dollars is what the analytics need (operator item, not this
  task); lever 6 design.

## 1. Finding

The Python half of the strike trim (`6d958ff1`, in every deploy since 09-04) makes
`_do_subscribe_chain` send per-symbol BBO subscriptions (template 100, bits 2) for **every**
`NatsOptionsFeed`, including the ES and NQ UOA taps built with `trade_only=True`
(`src/booksmart/options/feeds/factory.py:273`). The call at
`src/booksmart/options/feeds/nats_options_feed.py:970` has no `_trade_only` guard, and the plan
(`tasks/options-strike-trim-2026-08-31.md` §3.3) never exempted the taps. That is a defect in my
plan. Effect: the ES/NQ option-quote flood that Fix A (D351) removed on 08-21 is back, and it is
the demand that pins the Rithmic WSS flow at its path ceiling and queues the whole feed at the
sender.

Ruled out today: a worse network path (ICMP RTT and loss unchanged), the host (bridge CPU 16%),
and a GC-side change (GC's own BBO fell about 4x with the trim).

## 2. Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| `options.bbo.CME` was 8,038/s = 81.5% of 9,866 msg/s on NATS in the session; COMEX 1,402/s | measured | scratchpad `nats_rate_probe.py 12` via `docker compose exec` | 09-14 |
| 3,127 distinct CME option symbols quote BBO; 14 roots, NQU6 546, ESU6 234, the rest weeklies | measured | `cme_option_bbo_unsub.py 10` collect-only run, 51,512 msgs in 10 s | 09-14 16:00Z |
| The chain layer carries no BBO (bits `1\|2048`), so CME BBO comes only from per-symbol subs | mechanism | `nats_options_feed.py` `_chain_subscribe_command`; `tests/test_nats_options_feed_sprint.py:456-461` pins 2049 | 09-14 |
| `:970` runs for a trade-only feed | mechanism | `nats_options_feed.py:957-970`, no guard; `_trade_only` guards only snapshot emission at `:1637-1647` | 09-14 |
| Every deploy since 09-04 carried `6d958ff1`; running image built 2026-09-13T19:19:38Z | measured | `git merge-base --is-ancestor` per deploy sha; `docker image inspect` | 09-14 |
| Degradation starts 09-04 (heartbeat rtt avg 5.2 s, 8 reconnects), 85 reconnects on 09-11 | measured | bridge log per-day counts | 09-14 |
| NY session 13:30-15:40Z: 177 of 188 GC `feed_age_seconds` samples > 60 s, 131 > 300 s, mean 462 s | measured | `system_metrics` `component='bridge' and metric_name='feed_age_seconds'` | 09-14 |
| 7 `connection_lost` reconnects today; each resets feed_age 741-3,497 s to 18-62 s | measured | bridge log 11:00-15:20Z; 8/8 observations including 09-11 | 09-14 |
| Path is unchanged: ICMP 246-290 ms, 0% loss; bridge RX ~7.8 Mbps; heartbeat rtt 7.5-21.6 s | measured | `ping`, `/proc/net/dev` delta, bridge `rithmic.heartbeat rtt_ms` | 09-14 |
| A bridge socket reconnect replays only the bridge registry `_optionSymbolSubs` | mechanism | `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs`, `BeginSessionAsync` replay | 09-14 |
| A bridge CONTAINER restart or an ES/NQ container restart re-sends the tap subscriptions | mechanism | Python both-layer replay on `rithmic.status` reconnect and `_do_subscribe_chain` on start (impl report §2) | 09-14 |
| `unsubscribe_options_symbols` removes the entries from the bridge registry | mechanism | `SubscriptionManager.cs:478-508` | 09-14 |
| The working tree has no modified tracked files; HEAD `22efa96c` | measured | `git status --short` | 09-14 16:00Z |

## 3. Steps

### Step 1. Mitigation (seconds, reversible, no deploy)

The script is in the session scratchpad as `cme_option_bbo_unsub.py` and already copied to
`booksmart-booksmart-1:/tmp/cme_option_bbo_unsub.py`. It collects the symbols on
`rithmic.options.bbo.*.CME` for N seconds, then with `--apply` publishes
`{"action":"unsubscribe_options_symbols","symbols":[...],"exchange":"CME"}` in batches of 500.

```powershell
docker compose --env-file .env.prod -p booksmart exec -T booksmart python /tmp/cme_option_bbo_unsub.py 10 --apply
```

Verify, in this order:
1. Bridge log: about 7 lines `rithmic.option_symbols_market_data Unsubscribe 500 500 CME`
   (`Known` equal to `Count`; a lower `Known` is the drift signal and means the registry did not
   hold them, so say so).
2. `nats_rate_probe.py 12`: `rithmic.options.bbo.CME` falls to about 0/s.
3. `feed_age_seconds` falls at the next socket reconnect or as the sender queue drains. Do not
   force it with a bridge container restart: that triggers the Python both-layer replay, which
   re-sends the taps' 3,127 subscriptions and reverts the mitigation. Reconnects have come every
   20-25 min today on their own.

What reverts it: an ES or NQ container restart (`_do_subscribe_chain` runs again), a bridge
container restart (both-layer replay), and slowly the drift diff (joiners re-subscribe as spot
moves). So the code fix must be in the image before the next recreate.

### Step 2. Red test, then the guard (GLM via Cline)

Two commits, red first. Session runs the full gates; the implementer runs only file-scoped
commands under 30 s.

Brief for `cline -c <worktree> -m z-ai/glm-5.3-flash --thinking xhigh --auto-approve true "<brief>"`:

```text
Task: a trade-only NatsOptionsFeed must not subscribe per-symbol option BBO. Two commits.

Commit 1 (red). In tests/test_nats_options_symbol_band.py:
- Change the helper signature to `def _make_feed(*, trade_only: bool = False)` and construct
  `NatsOptionsFeed(config=RithmicOptionsConfig(), trade_only=trade_only)`. Nothing else in the
  helper changes.
- Append this class at the end of the file:

class TestTradeOnlyTap:
    async def test_a_trade_only_tap_asks_for_no_per_symbol_quotes(self, monkeypatch):
        feed, nc = _make_feed(trade_only=True)

        await _subscribe_band(feed, monkeypatch, ["OGM6 C3060", "OGM6 C3070"])

        assert _commands(nc, "subscribe_options_symbols") == [], (
            "a trade-only tap subscribed per-symbol BBO; the ES/NQ UOA taps quoting "
            "every strike is the flood the strike trim was meant to remove"
        )
        assert _commands(nc, "subscribe_options_underlying"), (
            "the chain subscribe (trades and open interest) must still go out"
        )

- Run: PYTHONPATH=src python -m pytest tests/test_nats_options_symbol_band.py -q
  Expected: exactly one failure, the new test, on the first assert (one
  subscribe_options_symbols command with both symbols). Every other test in the file passes.
- Run: python -m ruff check --no-cache tests/test_nats_options_symbol_band.py
- Commit only that file. Subject: test(options): pin that a trade-only tap sends no symbol BBO
  Body (wrapped at 72): the ES/NQ UOA taps run NatsOptionsFeed with trade_only=True and only
  need trades and open interest, which the chain subscribe already carries. Since the strike
  trim landed, _do_subscribe_chain also sends the per-symbol BBO band for them, which is the
  CME quote flood measured at 81.5% of NATS traffic on 2026-09-14.

Commit 2 (green). In src/booksmart/options/feeds/nats_options_feed.py, find exactly:

            await self._sync_symbol_subscriptions(set(option_symbols))

and replace with:

            if not self._trade_only:
                await self._sync_symbol_subscriptions(set(option_symbols))

  No other change. No comment.
- Run: PYTHONPATH=src python -m pytest tests/test_nats_options_symbol_band.py tests/test_nats_options_feed_sprint.py -q
  Expected: all pass.
- Run: python -m ruff check --no-cache src/booksmart/options/feeds/nats_options_feed.py
- Commit only that file. Subject: fix(options): keep trade-only taps off per-symbol BBO
  Body: what and why in two or three sentences; cite the red commit.

Anti-goals: do not touch the chain loop, the NATS subscribe loop below it, _sync_symbol_subscriptions,
_on_option_trade, factory.py, BaseOptionsFeed, or any other test. No emoji anywhere. Do not run
the whole test suite.
```

Session gates after the leg: `PYTHONPATH=src python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests`, output shown. Then the mutation matrix, at
the seam:

| Mutant | Expected kill |
|---|---|
| Delete the guard (restore `:970`) | the new test, first assert |
| Invert to `if self._trade_only:` | `TestFirstSubscribe::test_sends_the_whole_band_as_one_command` (and the new test passes) |
| Guard the chain loop as well | the new test, second assert |

Revert each, confirm green. If a test elsewhere asserts that a trade-only feed replays or tears
down per-symbol subs, it is asserting the defect; read it before editing it and say so in the
commit.

### Step 3. Deploy: ride the peer's c5 deploy

`ListAgents`, then `SendMessage` to the peer session: the two commits are on main and must be in
the image c5 ships; no config or `.env.prod` change; all three products recreate anyway. If the
peer is gone, the operator decides between an own deploy after 21:00Z and waiting. Never
`deploy.ps1 -Force`.

Acceptance after the recreate, written before it:
1. `nats_rate_probe.py 12`: `rithmic.options.bbo.CME` 0/s; `rithmic.options.bbo.COMEX` present.
2. Next socket reconnect: bridge `rithmic.option_symbols_resubscribe count` near the GC band size
   (about 1,250), not 4,854.
3. `feed_age_seconds` under 60 s across a full NY session; heartbeat rtt near 0.23 s.
4. ES/NQ UOA alerts still fire (`booksmart_data.uoa_alerts` rows for ES and NQ after the deploy).
   Their bid/ask context returns to the pre-09-04 state, which is none.

### Step 4. Runbook and scripts

Promote the two scratchpad probes into `scripts/` (they are also at `/tmp` in the booksmart
container until it restarts): `nats_rate_probe.py` (rate by subject class plus tick lag) and
`cme_option_bbo_unsub.py` (generalise the exchange to an argument; default to collect-only). Both
run inside the compose network via `docker compose cp` then `exec` from PowerShell.

`tasks/feed-latency-runbook.md`, in the order an operator asks the questions:
1. Is it late? `select time, instrument, value from system_metrics where component='bridge' and
   metric_name='feed_age_seconds' and time > now() - interval '2 hours' order by time desc;`
   `feed.last_tick_age` cannot see this; bridge `feed_age_seconds` can.
2. Is it demand? `nats_rate_probe.py 12`. Healthy: option BBO well under 3,000 msg/s total and
   COMEX the only option BBO class. Over that, find which class and which root grew.
3. Is it the path? `ping` RTT and loss against 246-290 ms and 0%; bridge RX from
   `/proc/net/dev` deltas against the ~8 Mbps ceiling; heartbeat `rtt_ms` in the bridge log
   against 230 ms. RTT up with ICMP flat means queueing from demand, not the path.
4. Fix it: (a) demand: the unsubscribe script per exchange; narrow `strike_band_dollars` on the
   live `config/` mount (read once, needs a product restart; see the AGENTS.md ordering check);
   (b) drain: a socket reconnect abandons the sender queue in seconds (a bridge container restart
   also replays every subscription, so only use it when the code is fixed); (c) supply: the
   vendor gateway and the wired A/B, both operator items.
5. Traps: `docker logs --since` needs a `Z` stamp (host is UTC+2); `--tail` past the file returns
   the rotated file; dotted metric keys are two columns; NATS is not on localhost; run container
   execs from PowerShell, not the Bash tool.

### Step 5. Lever 6 follow-up (plan only)

Bridge auto-reconnect when `feed_age` stays over a threshold for a sustained window. Evidence: 8/8
reconnects today reset a 700-3,500 s backlog to 18-62 s. Design points for the plan: threshold and
dwell (today's healthy regrowth after a reconnect reached 700 s in 10-20 min, so the trigger must
not fire on a normal post-reconnect ramp), a rate limit on self-reconnects, a log event and a
`system_metrics` row per trigger, and the fact that a socket reconnect replays the bridge registry
while a container restart replays from Python. Separate task file, planner per routing, reviewed
before code. It bounds lateness; it does not remove its cause.

### Step 6. Record

- Allocate the next `Dnnn` in `docs/work-inventory.md`: the finding, the ruled-out causes, the
  plan defect (mine), the mitigation and its reverts, the fix, lever 6 as follow-up.
- `tasks/options-strike-trim-impl-report.md` §3 item 2 says the Python half is not deployed; it
  has been since 09-04. Correct in place, keep the old sentence visible.
- Vendor thread (Rithmic ticket of 2026-09-01): their reply asked for the User ID, the broker, and
  whether other gateways show market data in R|Trader Pro. The 09-01 gateway test answered the
  third (ZA drops at login, SG refuses subscribe); no reply was sent. With the root cause on the
  demand side, this stays an operator item: answer the three questions only if the path lever is
  still wanted after step 3's numbers are in.

## 4. Operator items outside this task

- GC `strike_band_dollars` 200 and `max_days_to_expiry` 75: whether that is what the GC analytics
  need is a product question. Narrower means less traffic; the runbook names it as a lever.
- Wired A/B on the host link (lever 3) and the ZA gateway (lever 2) are supply-side and only
  matter if demand under the ceiling still leaves afternoons late.
- The strike-trim package-close council review is still owed (impl report §6).
