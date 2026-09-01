# Option-subscription strike-band trim - plan

Plan, 2026-08-31. This is the Q2 recommendation from `tasks/feed-latency-2026-08-31.md`,
ratified by the operator the same day ("q2, ok understood - ill go with your
recommendation"). Per D298 the recommendation and this design stay MINE. Implementation is
folded into this plan by the operator ruling of 2026-08-31 (no implementation at Fable max);
the implementer is **Opus 5 at `high`**, dispatched separately from the monitoring-criticals
implementer. Stop-on-gap: a contradiction between this plan and the tree is surfaced, not
filled with judgment.

⚠️ **Effort: this plan CONTAINS an `xhigh` boundary, and the implementer stops at it.**
Operator instruction 2026-09-01: pause and hand back for an effort change rather than pushing
through. At `high`: section 4's measurements, section 8's test authoring, the command plumbing
in `CommandListener.cs`, and the bits change in `_chain_subscribe_command`. **STOP before
section 3 items 2 and 3** - the bridge per-symbol subscription registry with its
replay-on-restart, and the Python subscription-state work (drift diff, restart replay, roll
clear). That is the async-ordering and replay-discipline surface the escalation rule names,
four paths have to stay consistent about which symbols are subscribed, and getting it wrong
drops GC option quotes silently rather than failing loudly.

## STATUS

- **STATUS:** plan written; NOT dispatched. Step 0 verifications are the implementer's.
  ⚠️ **EXCLUDED FROM THE BATCHED DEPLOY WINDOW of the 2026-09-01 ruling, on a recommendation
  of mine the operator took.** Its rollback IS the deploy ordering (bridge first, then Python;
  DECIDED item 3 below), so folding it into a 26-commit recreate deletes the rollback path,
  and it is the only queued item that can drop GC option quotes silently rather than loudly.
  It gets its own later window or none. Do not hold the batch for it.
- **LAST UPDATED:** 2026-09-01, recording the batch exclusion.
- **DONE:**
  - this file (the design, every surface verified against the tree the same day).
- **NEXT:** dispatch the implementer. NOT dispatched - the operator gates the spend. When
  dispatched: Opus 5, effort `high`, scope = section 4 through section 8 of this file at the
  commit that landed it, report path `tasks/options-strike-trim-impl-report.md`; `ls` that
  path to see whether a dead agent left anything behind.
- **DECIDED:** (mine, ratified; per D298 they stay mine)
  1. The cut happens at the RITHMIC SUBSCRIPTION, not at consumption. Python already discards
     far-OTM quotes on arrival; only a subscription change stops paying wire cost for them.
  2. Chain subscriptions drop to trade+OI bits; in-band strikes get BBO per symbol (section
     3). Far-OTM trades keep flowing, so UOA loses nothing.
  3. Rollback is deploy ordering, not a feature flag (section 3, item 5).
  4. Step 0 measurements gate the build; any Rithmic reject aborts to status quo.
- **OPEN:**
  - Step 0(a): Rithmic bits semantics for two subscribes of the same underlying (replace or
    union) - measured, not assumed.
  - Step 0(c): per-login subscription-count acceptance at ~1,300 symbols - not documented
    anywhere in this repo; staged probe is the only honest answer.

## 1. Why

From `tasks/feed-latency-2026-08-31.md`: one Rithmic WSS TCP flow (ZA to rprotocol-nyc,
245ms RTT, ~0.1% loss) is loss-capped at roughly 8-17 Mbps, and open-hour demand queues the
whole feed at Rithmic's sender. Measured on the wire the same day: **2,669 distinct quoting
GC option symbols** across 11 expiration roots, roughly **73% of all feed messages**, while
Python tracks **1,280 strikes** (the ±$200 band around spot). The ~1,400 out-of-band strikes
are paid for on the constrained flow and discarded on arrival. Cutting their BBO at the
subscription removes on the order of a third of total feed demand - directly against the
ceiling that causes the delay the operator sees.

## 2. Verified mechanism map (all measured 2026-08-31; anchor on identifiers)

- **Template 105 has no strike filter.** `subscribe_options_underlying` builds
  `RequestMarketDataUpdateByUnderlying` with `TemplateId = 105, UnderlyingSymbol = ...`
  (`SubscriptionManager.cs:399-406`); the request is per underlying+exchange+expiry, whole
  chain. Strike-level selection cannot be expressed on 105.
- **The bits vocabulary already exists end to end.** Default option bits are
  `1 | 2 | 2048` = LastTrade | BBO | OpenInterest (`CommandListener.cs:20`);
  `ResolveOptionUpdateBits` honours a per-command override (`:39-40`, applied at `:192`).
  Python already sends `update_bits` on the chain subscribe when `trade_only`
  (`nats_options_feed.py:53` `_TRADE_ONLY_UPDATE_BITS = 1 | 2048`, `:352-360`), and the D236
  UOA tap feed already runs `trade_only=True` (`factory.py:273`). Nothing new has to be
  invented for "chain without BBO"; it ships today.
- **Publisher routing is symbol-shape based, not subscription based.** Spaced option symbols
  (`"ROOT C####"` / `"ROOT P####"`) route to `rithmic.options.{bbo,trade}.*`
  (`NatsPublisher.cs:15`, `IsOptionSymbol` `:110-146`). Any subscription path that delivers
  an option symbol reaches the options subjects; no router change is needed.
- **The per-symbol futures path sends the WRONG bits for options.** The plain `subscribe`
  command uses hardcoded `LastTrade | Bbo | OrderBook` (`SubscriptionManager.cs:39-42`).
  OrderBook per option strike is either a reject or a new flood, so per-symbol option BBO
  needs a new bridge command rather than reuse of `subscribe`.
- **Python already owns the band.** It computes the in-band set (`strike_band_dollars`,
  filter inside `_do_subscribe_chain`), holds per-symbol NATS subscriptions
  (`_subscribed_symbols` / `_subscribed_tokens`, `nats_options_feed.py:170-171`), gates on a
  fresh spot (`_fresh_spot` `:740`), runs a drift resubscribe task (`:822-830`), replays
  after a bridge restart (`resubscribe_after_bridge_restart` `:362`), and clears on roll
  (`on_contract_roll` `:395`). The trim extends these; it invents no new state machine.
- **The UOA far-OTM tap rides the chain TRADE stream** via a wildcard NATS trade
  subscription (`:812-815`): trades of symbols never subscribed per-symbol still reach it.
  So trades must keep flowing for the whole chain. The trim cuts BBO only.

## 3. Design (locked)

1. **Chain subscriptions drop to trade+OI bits.** `_chain_subscribe_command` sends
   `update_bits = 1 | 2048` unconditionally (the `if self._trade_only:` guard goes; the
   constant gets a chain-scoped name; `trade_only` keeps its D236 snapshot-skip meaning,
   `nats_options_feed.py:1568-1571`, untouched). Effect: Rithmic stops sending BBO for the
   chains; trades and OI continue for every strike, so the UOA tap and the OI forward-merge
   (`MessageRouter.cs:307-314`) are intact.
2. **New bridge command pair `subscribe_options_symbols` / `unsubscribe_options_symbols`.**
   Fields: `symbols[]`, `exchange`, optional `update_bits` defaulting to `2` (BBO only).
   `CommandListener` dispatches to a new `SubscriptionManager.SubscribeOptionSymbolsAsync`
   that loops the EXISTING template-100 `RequestMarketDataUpdate` per symbol with the caller
   bits (not `MarketDataUpdateBits`), plus a registry dict for replay-on-restart mirroring
   `_byUnderlyingSubs` in `RestoreSubscriptionsAsync` (`SubscriptionManager.cs:384-410`).
   No `.proto` change (template 100 already exists), no `MessageRouter` / `NatsPublisher`
   change (routing is by symbol shape, section 2).
3. **Python subscribes the band per symbol.** After the band filter in `_do_subscribe_chain`,
   send `subscribe_options_symbols` for the in-band symbol list - the same set that already
   gets per-symbol NATS subscriptions. The drift task diffs old and new in-band sets and
   sends unsubscribes for leavers, subscribes for joiners (extends the existing drift
   resubscribe); `resubscribe_after_bridge_restart` replays BOTH layers (trade-only chains
   plus the symbol list); `on_contract_roll` clears the symbol subscriptions along with the
   chains.
4. **No duplicate trades by construction.** Chains carry bits 1|2048, per-symbol carries 2:
   no symbol holds the trade bit twice. If Rithmic resolves overlapping subscriptions
   differently, step 0(d) catches it before the build proceeds.
5. **Rollback is deploy ordering.** Bridge ships first (the new command is inert until
   called), Python second. Revert = redeploy the previous Python image; the chains
   resubscribe at full bits and the wire returns to today's state. No feature flag: the
   ordering gives the same staged property without speculative config.

## 4. Step 0 - measurements BEFORE any code (off-RTH; paste every output in the report)

Stop-on-gap applies to each: a result that contradicts the design aborts the build and comes
back as a finding, not a workaround.

- **(a) Bits semantics on a doubly-subscribed underlying.** Today the main GC feed
  (1|2|2048) and the D236 tap (1|2048) both chain-subscribe the same roots, and the bridge
  registry `_byUnderlyingSubs` keys on (underlying, exchange, expiration) with a replace
  semantic (`SubscriptionManager.cs:328`). Full BBO streams today, so either ordering luck
  or server-side union is at work. Read `SubscribeOptionsByUnderlyingAsync` (`:313-350`),
  then establish on the wire what two subscribes at different bits produce. After the trim
  both senders converge on 1|2048, so the collision becomes benign - but name the mechanism
  first, with an observation, because it decides whether the tap can clobber a needed sub
  during the transition.
- **(b) Per-symbol option BBO works.** Subscribe ONE option symbol with bits 2 through the
  new command (or a branch build of it), confirm BBO arrives on
  `rithmic.options.bbo.{sym}.{exchange}` and nothing else changes.
- **(c) Scale acceptance.** Staged 50, then 300, then ~1,300 per-symbol subscriptions,
  watching the `rithmic.*subscription_error` subjects (`MessageRouter.cs:411-416`) and feed
  health. ANY reject or instability: abort, report, status quo stands. Rithmic per-login
  subscription caps are documented nowhere in this repo; this probe is the only honest way
  to learn them.
- **(d) Trade-duplication check.** One strike subscribed both ways during an overlap window;
  count trade publishes for it.

## 5. Measurement close gate

Before/after with the preserved NATS probe (`opt_sym_count.py`, 10s distinct-symbol count on
`rithmic.options.bbo.>`, run from inside the compose network per the D279 route): expect
~2,669 quoting symbols to fall to ~1,280 (in-band only). Record the options share of feed
messages (bridge metrics, `IncrementOptionsBbo` vs total) before and after. Then re-read
`bridge.feed_age_seconds` at the next US-afternoon demand peak against the 2026-08-31
baseline in `tasks/feed-latency-2026-08-31.md` - that number is the point of the whole
change.

## 6. STOP conditions engaged

- Bridge changes stay inside `CommandListener.cs` and `SubscriptionManager.cs` using the
  EXISTING protobuf templates 100 and 105. If any `.proto` file needs to change, STOP
  (AGENTS.md protobuf condition).
- `BaseOptionsFeed` is untouched; everything lands inside `NatsOptionsFeed` and the factory.
  If the interface must move, STOP and surface it.
- Bridge xUnit tests do not run in the image build (the Dockerfile copies `src/` alone). Run
  them via the SDK container per the AGENTS.md command, off-RTH, after reading host memory
  first (a build bounced the Docker engine mid-RTH on 2026-08-18).

## 7. What is not lost (the zero-loss claim, per consumer)

- Analysts / GEX / specialists: read in-band quotes. Kept (per-symbol BBO).
- UOA: reads trades, including far-OTM, via the wildcard tap. Kept (chains keep bit 1).
- OI merges: kept (chains keep bit 2048).
- Far-OTM BBO: was already discarded on arrival by Python; only the wire paid for it. That
  payment is what stops.

## 8a. The EXPIRATION dimension is closed: do not trim it (measured 2026-09-01)

The operator asked whether the expiration scope is also worth cutting, recalling it as "3 months".
It is `max_days_to_expiry: 75` and `weekly_max_days_to_expiry: 14`
(`config/templates/gc-default.yaml:106-107`). **Recommendation: change neither.** Three measured
reasons, and the second is on its own sufficient.

**1. The cap does not bind.** The furthest expiry in the live chain is 23 DTE. Nothing at all sits
between 24 and 75 days, so lowering 75 to 30 would remove exactly zero symbols from the wire.

**2. The one expiry worth cutting for bandwidth carries the signal.** Latest GC snapshot,
2026-09-01 15:02:45Z, spot 4407.75, 1,232 strikes over 11 expirations:

| expiry | DTE | strikes | % strikes | % of abs GEX | total OI |
| --- | --- | --- | --- | --- | --- |
| 2026-09-01 | 0 | 200 | 16.2 | 5.18 | 4,039 |
| 2026-09-02 | 1 | 200 | 16.2 | 8.49 | 5,130 |
| 2026-09-03 | 2 | 200 | 16.2 | 3.23 | 2,617 |
| 2026-09-04 | 3 | 200 | 16.2 | 7.92 | 5,597 |
| 2026-09-08..15 | 7-14 | 232 | 18.8 | 11.28 | 9,176 |
| **2026-09-24** | **23** | **200** | **16.2** | **63.91** | **64,241** |

The 23-DTE monthly is 16.2% of the strikes and **63.9% of the gamma exposure**, with more than ten
times the open interest of any other expiry. Cutting the far end of the range cuts the GEX signal
first and the bandwidth second.

⚠️ **My prediction before running this was wrong and is recorded as wrong.** I predicted the
near-dated expiries would dominate GEX, on gamma decay. They do not: OI concentration at the
monthly dominates, and it is not close. Gamma per contract is only half the product.

**3. Lowering the cap walks back toward a known outage.** `products/base.py:288-292` records that
with GCZ6 active the old derivation emitted OGZ6 and OGG7 at DTE 92 and 155, both past the 75-day
cap, so every monthly instrument was pruned, no quote survived the `not is_weekly` predicate, and
the engine omitted the MONTHLY bucket entirely (`docs/gex-ladder-dark-buckets-2026-08-24.md`). The
cap is already close enough to that edge to have fallen over it once.

🔑 **So the waste is in STRIKES, not expirations, which is what this plan already targets.** Live
heap census the same hour: `options_feed._subscribed_symbols` 1,592 and `options_feed._quotes`
1,232, against roughly 2,669 symbols quoting on the wire (measured 2026-08-31). About half the
option BBO crossing the constrained link is discarded on arrival, and every bit of that is
out-of-band strikes rather than out-of-range expiries. Section 1's sizing stands unchanged.

## 8. Tests, mutations, close

Red-before-green binds. Red first, committed alone: Python tests for the chain command
carrying 1|2048 unconditionally, the band-set subscribe emission, the drift diff
(unsubscribe leavers / subscribe joiners), roll clearing symbol subs, and restart replay
carrying both layers; bridge xUnit for command parse, per-symbol request bits, and registry
replay. Mutations at minimum: the chain bits constant, the drift diff direction, the replay
loop, the default per-symbol bits. Gates: `PYTHONPATH=src python -m pytest tests -q`,
`python -m ruff check --no-cache src scripts tests`, and the bridge suite via the SDK
container. At close: allocate the D-row in `docs/work-inventory.md` (grep the highest
`**Dnnn**` then; D483 as of 2026-08-31), recorded per D298 as *operator went with a decision
I recommended*; write `tasks/options-strike-trim-impl-report.md`; update this STATUS block
as steps land, not at the end. Deploys ship from the peer session (D480), off-RTH, with the
`.env.prod` staged-deploy check (D340/D305) before any recreate.
