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

- **STATUS:** **IMPLEMENTATION CLOSED, 2026-09-02.** All three section 3 items are committed
  with both gates green; the record is D498 and the handoff is
  `tasks/options-strike-trim-impl-report.md`. The `xhigh` boundary above was cleared by the
  operator's handshake of 2026-09-02T04:40Z ("changed to xhigh, continue"). **Not deployed on
  the Python side**, and that is the only thing standing between this and production.
  ⚠️ **STILL EXCLUDED FROM THE BATCHED DEPLOY WINDOW of the 2026-09-01 ruling, on a
  recommendation of mine the operator took.** Its rollback IS the deploy ordering (bridge
  first, then Python; DECIDED item 3 below), so folding it into a 26-commit recreate deletes
  the rollback path, and it is the only queued item that can drop GC option quotes silently
  rather than loudly. It gets its own later window or none. Do not hold the batch for it.
  ⚠️ **The bridge half riding the batch is NOT a breach of that exclusion, it is DECIDED 6.**
- **LAST UPDATED:** 2026-09-02T08:05Z. **Items 1, 2 and 3 are all DONE**: each red first, then
  green, each with its own mutation matrix and no survivors anywhere (8 of 8 on the bridge,
  12 of 12 on the Python half). Both gates are run and green. What is left is the record: the
  `Dnnn` row and the implementation report. 0(d) is deferred to an RTH window because off-RTH
  trade volume cannot answer it; 0(c) stays held on the operator's word.
- **DONE:**
  - this file (the design, every surface verified against the tree the same day).
  - section 8a: the expiration dimension measured and closed (`97d8142e`).
  - **anchor re-verification against the tree at `ae6bab7f`** (the plan was written 08-31 and
    the peer session has committed ~40 times since). Everything resolves, with drift:
    `CommandListener.cs` is under `src/Nats/`, not `src/Rithmic/` as section 3 item 2 implies;
    `_TRADE_ONLY_UPDATE_BITS` is still `nats_options_feed.py:53`; the `trade_only` chain guard
    is `:358-359` (plan said `:352-360`) and the D236 snapshot skip is `:1580` (plan said
    `:1568-1571`). No design consequence; anchor on the identifiers.
  - **Step 0(a), READ half** - section 4a below. The wire half is still open.
  - **section 8's tests, red first (`98ac91af`), then the bridge half green (`342d568a`).**
    Nine tests, 265 passed / 0 failed, compiled in the SDK container. Section 3 item 2's
    command plumbing is done; its subscription REGISTRY is deliberately absent (DECIDED 7).
  - **the mutation pass on those nine arms: seven applied, six killed.** M7, deleting the
    `symbols.Count == 0` early return, SURVIVED and was predicted to - the loop over an empty
    list already sends nothing, so its only effect is a log line, and no arm here reads logs.
    Kept as a survivor rather than given a log-capture arm written to turn the matrix green.
  - **DECIDED 5, 6 and 7 recorded as D495** in `docs/work-inventory.md`, because this file
    closes and the item-1 deploy coupling has to outlive it.
  - **Step 0(b), PROVEN on the wire, and Step 0(a)'s WIRE half with it** - section 4b.
    `0 -> 189` on ten December strikes with a guaranteed-zero baseline, replicated at
    `0 -> 135`. H2 (per-symbol supersedes the chain) and H4 (rejected) are both refuted, so
    the design's core assumption holds. Probe subscriptions were cleaned up and verified at
    **0 residual**.
  - **item 2's registry tests, RED and committed alone.** Ten tests in
    `SubscriptionManagerTests.cs`; 7 fail, 28 pre-existing still pass. The sharpest red is
    `UnsubscribeOptionSymbols_SendsTheRecordedBits` (expected 2, actual 2049), which is wrong
    on the wire today rather than merely unrecorded. Three pass, two of them vacuously
    against the stub, and the mutation pass decides whether they are load-bearing.
  - **item 2 GREEN (`65218f75`)**: `_optionSymbolSubs` keyed `symbol:exchange`, surviving
    `ClearAll()`, per-symbol rollback, recorded bits on unsubscribe,
    `ResubscribeOptionSymbolsAsync`, and the replay call wired into `RithmicConnection.cs`
    after `ResubscribeByUnderlyingAsync`. 275 passed, 0 failed.
  - **the mutation pass: eight applied, EIGHT killed, no survivors.** M1 clearing the
    registry in `ClearAll`, M2 unsubscribing on the caller's mask, M3 a replay that sends
    nothing, M4 never removing the record, M5 and M6 no-op rollbacks, M7 deleting the
    reconnect call site, M8 recording a constant mask. Two results worth keeping:
    - **M5 is what made the pass worth running.** It killed
      `DoesNotRecordAFailedSend` and `KeepsTheSymbolsSentBeforeAFailure`, the two arms that
      had passed VACUOUSLY against the red commit's stub. Without the mutation they would
      have shipped as decoration.
    - **M7 SURVIVED the first pass and is now killed by a test written for it.** Nothing
      drove `BeginSessionAsync`, so deleting the replay call left the entire registry inert
      with the suite green. That is the exact defect this item exists to prevent, so it was
      pinned rather than recorded: `BeginSession_ReplaysThePerSymbolOptionRegistry` arranges
      through the public API on a capturing `SubscriptionManager`, swaps it in by reflection
      (`SendFrameAsync` drops frames on a closed socket, so the connection can observe
      nothing itself) and asserts the template-100 Subscribe comes back. 276 passed.
      ⚠️ **The identical exposure on `ResubscribeByUnderlyingAsync` and
      `ResubscribeFuturesAsync` is PRE-EXISTING and is left alone** per the minimal-blast-
      radius rule; it is named here because the same one-line deletion would silence a chain
      replay just as quietly, and the new test shows the seam that would pin it.
    ⚠️ **The first run of the matrix returned ANCHOR-MISS on all eight**, which reads as a
    source mismatch and is not one: both files are wholly CRLF and the anchors were written
    with `\n`. A uniform zero across eight independent anchors, one-liners included, is the
    signature of the harness rather than the tree. Same class as `tasks/lessons.md`'s
    line-ending mutation cases.
  - **items 1 and 3, RED together (`10b96db8`)**, per DECIDED 5: item 1 alone in production is
    a silent GEX blackout. Seven fail, 23 pass. The sharpest red is the inverted control
    `test_a_quoted_feed_drops_chain_bbo_as_well`, whose `KeyError: 'update_bits'` says the
    quoted chain sends no bits at all today. Three of the new arms pass vacuously, all three
    guarding against over-recording, and the mutation pass decides them.
    ⚠️ **The first attempt at this commit was REFUSED by the `test_hygiene` hook (D497)** for
    three asserts reading `._bridge_symbol_subs`. The pragma was not used: every one had a
    published-command or snapshot equivalent, two were redundant with arms that already
    existed, and the third became `test_leaves_nothing_for_a_later_restart_to_replay`. That
    third arm turned out to be the only thing in the suite that catches P9 below, so the hook
    did not merely reshape a test, it found a hole.
  - **items 1 and 3 GREEN**: `_CHAIN_UPDATE_BITS` sent unconditionally, `_SYMBOL_UPDATE_BITS`
    at 2, a `_bridge_symbol_subs` set diffed in `_sync_symbol_subscriptions`, leaver quote
    eviction, both layers replayed in `resubscribe_after_bridge_restart`, and the strike
    teardown folded into `_unsubscribe_active_roots` so the roll and the disconnect paths are
    covered by one change. **Gates: 7,290 passed / 1 skipped, and ruff `--no-cache` clean.**
  - **the Python mutation pass: twelve applied, TWELVE killed, no survivors**, and every
    predicted kill landed. Two results worth keeping:
    - **P9, the roll that sends its unsubscribes and then keeps the registry**, is caught by
      exactly one arm, the one the hygiene hook forced into existence. A registry surviving
      the roll replays expired strikes at the next bridge restart.
    - **P4 and P8 killed `test_an_unchanged_band_sends_nothing`, and P12 killed
      `test_sends_no_symbol_command_when_none_are_held`**, so all three of the vacuous passes
      are load-bearing. P1 and P2 also killed two pre-existing sprint arms that had been
      pinning the trade-only tap alone, which is right: item 1 collapses the two chain paths
      into one, so those arms now cover every feed.
- **DECIDED, item 2's registry lives in the BRIDGE, not in Python**, which is what the plan
  says and reverses the docstring I left at `SubscriptionManager.cs:421-423` last pass. This
  is a coding decision and therefore mine. The measurement that settles it:
  `RithmicConnection.cs:196-226` replays `_byUnderlyingSubs` on every Rithmic SOCKET
  reconnect with the bridge process alive, while Python's `add_bridge_restart_callback` fires
  only on a bridge PROCESS restart, detected from `uptime_seconds` in `rithmic.status`
  (`nats_feed.py:911-916`, `:1075-1080`). A Python-only registry therefore loses in-band BBO
  on every socket reconnect while trades and open interest keep flowing, so `last_tick_age`
  and every other liveness check stays green through a silent quote blackout. The soak record
  has 299 reconnects, so this is routine, not a corner case. The wrong docstring is corrected
  in the same change.
- **NEXT: nothing in this plan. It is CLOSED for implementation.** All three code items are
  committed, both gates are green, the decision is **D498** (`434c070d`) and the handoff is
  `tasks/options-strike-trim-impl-report.md`, which carries the deploy contract and an
  acceptance criterion written before the deploy rather than after it. What remains is not
  implementation: the deploy, Step 0(d) at RTH, and Step 0(c) on the operator's word.
  ⚠️ **THE DEPLOY IS NOT MINE AND NOT THIS PLAN'S** (D480): the Python half ships from the
  peer session, and it ships SECOND, after the bridge. The bridge half is already deployed
  (`5f29deb4`, 2026-09-01T21:20Z), so the ordering constraint is already satisfied and the
  Python half can go in any later window. Until it does, production runs the bridge's new
  command surface with nothing sending to it, which is inert by construction.
  **Step 0(d) at an RTH window** is confirmatory and does not gate the deploy; **Step 0(c)
  stays held** for the operator's explicit word, being ~1,300 additive subscriptions.
  **Step 0(b), (c) and (d) come first and need the bridge DEPLOYED**, not merely built, since
  they reach `subscribe_options_symbols` over NATS from inside the compose network.
  ✅ **DEPLOYED and CONFIRMED 2026-09-01T21:20Z**, so that half of this field is closed.
  `git merge-base --is-ancestor 342d568a 5f29deb4` exits 0, the image carries
  `booksmart-rithmic-bridge:5f29deb4`, and the container was created 21:14:45Z, started
  21:15:02Z, 0 restarts. The peer confirms the bridge is connected to Rithmic.
  ✅ **Step 0(b) and 0(a)-wire are now DONE; section 4b holds the numbers.** What is left of
  Step 0 is **(d) at RTH** and **(c) on the operator's word**. The three constraints below
  stand as written; their current state is: **1 discharged** (the run was after the 22:00Z
  reopen), **2 unchanged** (still held), **3 deferred, not discharged** - the zero direction
  could not be read because the entire options firehose produced 1 to 13 trades per window
  off-RTH, so 0(d) moves to an RTH window and is now confirmatory rather than exploratory.
  ⚠️ **THREE constraints found after the plan was written, and the first one blocked that night.**
  1. **(b), (c) and (d) cannot run inside the 21:00-22:00Z CME break.** Section 4 says
     "off-RTH", which the break satisfies, but all three read a POSITIVE wire signal: (b)
     confirms BBO ARRIVES, (c) watches for rejects under load, (d) counts trade publishes.
     A closed market produces silence, and silence is indistinguishable from a failed
     subscribe - the exact failure direction (c)'s own warning names. Run them after the
     ~22:00Z reopen, still off-RTH.
  2. **(c) is ADDITIVE load and falls under the standing "makes the system more active"
     flag**, so it is handed over rather than taken. Its ~1,300 per-symbol subscriptions sit
     ON TOP of the existing chain subscriptions, because item 1's chain-bits change is held
     until the Python half (DECIDED 5). So the probe temporarily raises wire load on a feed
     with measured lateness peaks of 1,440-2,791s, on the same login. (b) and (d) are one
     symbol each and carry no such flag.
  3. **(d) has to check the ZERO direction, not just the doubled one.** The plan says "count
     trade publishes", which reads as a doubling check, and section 3 item 4 argues no symbol
     holds the trade bit twice. But section 4a established that the bridge sends
     unconditionally and cannot union, so how Rithmic resolves a per-symbol bits-2 subscribe
     against a chain 1|2|2048 for the same symbol is unknown server-side behaviour. If the
     per-symbol frame SUPERSEDES the chain for that symbol, its trades stop. Predict the
     count before running and record which of 0x, 1x or 2x came back; 0x aborts the build
     harder than 2x does.
  To repeat the
  compile: `docker run --rm --memory 3g --memory-swap 4g -v <repo>:/src
  -w /src/services/rithmic-bridge mcr.microsoft.com/dotnet/sdk:8.0 dotnet test`, with
  `Memory\Available MBytes` read first (section 6; it ran at 1,897 MB, and was refused by that
  rule at 1,635 MB).
- **DECIDED:** (mine, ratified; per D298 they stay mine)
  1. The cut happens at the RITHMIC SUBSCRIPTION, not at consumption. Python already discards
     far-OTM quotes on arrival; only a subscription change stops paying wire cost for them.
  2. Chain subscriptions drop to trade+OI bits; in-band strikes get BBO per symbol (section
     3). Far-OTM trades keep flowing, so UOA loses nothing.
  3. Rollback is deploy ordering, not a feature flag (section 3, item 5).
  4. Step 0 measurements gate the build; any Rithmic reject aborts to status quo.
  5. **Section 3 item 1 (the chain bits change) is HELD until item 3 exists, and the reason
     is deploy coupling rather than effort.** It is one line and it is inside the `high`
     boundary, so the plan listed it here. But `deploy.ps1` builds HEAD, and item 1 deployed
     WITHOUT item 3 sends the main GC chain subscribe at `1|2048`, which stops all option
     BBO while nothing has yet bought it back per symbol: a total GEX blackout, silent. The
     plan's own item 5 already ships the Python side as ONE unit, so holding item 1 is
     implementing the plan rather than deviating from it. Item 1 lands in the same session as
     item 3, at `xhigh`.
  6. **The bridge half MAY ride the batched window; that is the plan's "bridge ships first",
     not a breach of the exclusion.** The new commands are unreachable until Python calls
     them, and Python will not call them until items 1 and 3 ship together. So the bridge
     going out early costs the wire nothing and turns Step 0(b)/(c) from a branch-build probe
     into a probe against the deployed bridge, which is strictly better evidence.
  7. **The replay registry is deliberately ABSENT from this pass** (`high` stops before it).
     `SubscribeOptionSymbolsAsync` is stateless: it sends and returns. There is no production
     surface for that gap, because nothing calls the command yet, and leaving dedup, the
     desired-set registry, `ClearAll()` interaction and restart replay to ONE session is the
     point of the boundary - four paths have to agree on which symbols are subscribed.
- **OPEN:**
  - Step 0(a) WIRE half: what Rithmic does with two template-105 Subscribes at different bits.
    The read half (section 4a) settles that the bridge sends both frames and keeps only the
    last locally, so union-or-replace is purely a server-side question.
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

⚠️ **"BEFORE any code" holds for (a) alone. Measured 2026-09-01: (b), (c) and (d) cannot run
until the bridge command EXISTS AND IS DEPLOYED, so they sit after the bridge half, not before
it.** Step 0(b) already anticipates half of this with its "or a branch build of it", but the
deeper constraint is the bridge image: the command is reached over NATS from inside the compose
network, so a branch build is not enough either. The running bridge has to carry it. That makes
the true order **bridge half green, bridge deployed, then (b), (c), (d), then the Python half at
`xhigh`** - and it means Step 0 cannot gate the bridge half, only the Python one. Which is
correct on the merits: the bridge command changes no traffic until Python calls it.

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
  watching for rejects and feed health. ANY reject or instability: abort, report, status quo
  stands. Rithmic per-login subscription caps are documented nowhere in this repo; this probe
  is the only honest way to learn them.
  ⚠️ **Corrected 2026-09-01: those are LOG EVENTS, not NATS subjects, so a probe that
  subscribes to them receives nothing and reads as a clean run.** `rithmic.subscription_error`
  (`MessageRouter.cs:390`), `rithmic.options_underlying_subscription_error` (`:416`) and
  `rithmic.dbo_subscription_error` (`:430`) are all `_log.Warning` event names; nothing
  publishes them to NATS. Watch `docker compose logs rithmic-bridge` for the strings instead.
  The failure direction is the dangerous one: silence means "not listening", and it is
  indistinguishable from "no rejects".
- **(d) Trade-duplication check.** One strike subscribed both ways during an overlap window;
  count trade publishes for it.

## 4a. Step 0(a), read half: the bridge sends both frames and remembers one

Read at `ae6bab7f`. `SubscribeOptionsByUnderlyingAsync` (`SubscriptionManager.cs:319-351`)
does two things on every call, and only one of them is conditional on prior state:

- **Local registry: replace.** `_byUnderlyingSubs[key] = (...)` at `:332` is an indexer
  assignment on key `underlying:exchange:expiration` (`:323`). A second subscribe at different
  bits overwrites the first, and the code says so in its own comment at `:324-327`.
- **Wire: unconditional send.** `SendByUnderlyingRequestAsync(..., Subscribe, ...)` at `:336`
  fires every time, carrying the CALLER's bits. There is no "already subscribed" short-circuit
  on this path, unlike `SubscribeMarketData` (`:119-129`).

**So both frames reach Rithmic and the bridge cannot produce a union.** Whatever resolves
`1|2|2048` against `1|2048` for the same chain is server-side, which is what makes 0(a)'s wire
half necessary and also what bounds it: no amount of bridge reading can answer it.

**The consequence the plan asked for, and it is worse than "ordering luck".** The main GC feed
and the D236 tap chain-subscribe the same roots at different bits through the same
`SubscriptionManager`, so they collide on one registry key. After a reconnect,
`ResubscribeByUnderlyingAsync` (`:382-397`) replays `_byUnderlyingSubs.Values` - **one entry per
key, holding whichever bits were written last**. If the tap wrote last, the replay asks for
`1|2048` and option BBO is dark until the main feed's own
`resubscribe_after_bridge_restart` re-sends. That is a live latent defect today, independent of
this trim, and it is a plausible contributor to post-reconnect GEX gaps.

*Not measured:* whether it has ever actually fired. Both feeds do re-subscribe after a bridge
restart, so the window is bounded by their relative timing, and BBO is flowing now.

🔑 **The trim CLOSES this rather than inheriting it.** After section 3 item 1 both senders
converge on `1|2048`, so the collision becomes benign by construction and the in-band BBO moves
to the per-symbol layer, which is keyed by symbol and cannot collide with a chain key.

## 4b. Step 0(b) MEASURED and PROVEN; 0(a) wire half answered; 0(d) deferred to RTH

Run 2026-09-01T23:16Z to 23:45Z, market open since 22:00Z, off-RTH. Probes were throwaway
scripts run inside the compose network per the D279 route (`docker cp` then `exec` from
PowerShell, `NATS_URL=nats://nats:4222`).

**Premise check first, and the first attempt at it was a false negative worth recording.**
Grepping the deployed bridge binary for `subscribe_options_symbols` returned NOTFOUND against
`/app/RithmicBridge.dll`, a file that does not exist; the assembly is `/app/BookSmart.dll`.
Re-run with a control (`list_options`, a literal that predates this work) and with NULs
stripped, since .NET stores string literals as UTF-16 and a plain grep misses them:

```
control list_options: 1
target subscribe_options_symbols: 1
target unsubscribe_options_symbols: 1
```

### The isolation problem, which the plan did not anticipate

Step 0(b) as written says "subscribe ONE option symbol, confirm BBO arrives". That cannot
work as an experiment: **every symbol in the chain already receives BBO**, so arrival proves
nothing about causation. The first run picked its target by trade activity, which forced it
onto a chain-covered symbol (`OG1U6 C4500`) and returned 10 BBO before, 6 during, 6 after,
against a firehose that itself moved 24,359 to 20,092 to 40,283 in the same three windows.
That is not a measurement.

**The fix is a guaranteed-zero baseline.** The GC chain covers GCV6 September expiries
through 20260924 plus GCX6 20261027, read off the `subscribe_options_underlying` commands in
the bridge log. **GCZ6 (December) is chain-subscribed nowhere**, so an OGZ6 strike is silent
by construction and `0 -> N` is unambiguous. `list_options` on OGZ6 returned 1,810 real
instruments; the ten nearest 4400 were taken as targets.

| phase | window | target BBO |
|---|---|---|
| baseline, expect 0 | 45s | **0** |
| after per-symbol subscribe, bits 2 | 60s | **189** (all ten symbols, 8 to 26 each) |
| replication in a later run | 30s | **135** (all six symbols) |

**0(b) is PROVEN.** Per-symbol template-100 subscription at bits 2 delivers BBO for symbols
the chain does not carry, and it delivered on every symbol asked for, twice.

Bridge-side dispatch is clean in both directions and there were **no rejects**:

```
nats.command_received  ... action=subscribe_options_symbols   23:24:36.42Z
rithmic.option_symbols_market_data  request:1 count:10 exchange:COMEX update_bits:2
nats.command_received  ... action=unsubscribe_options_symbols 23:25:39.42Z
rithmic.option_symbols_market_data  request:2 count:10 exchange:COMEX update_bits:2
```

No `subscription_error`, no `command_unknown`, no `dispatch_error`, no exception. **H4
(request rejected) is refuted.**

### 0(a) wire half: templates 100 and 105 are INDEPENDENT registrations

Section 4a proved the bridge cannot union and left the server-side resolution open. It is now
answered, and it is the answer the design needs. On the chain-covered `OG1U6 C4500`, BBO
continued through both a per-symbol subscribe at bits 2 **and** the matching unsubscribe. Had
template 100 replaced the chain's template-105 registration, removing it would have darkened
the symbol. It did not.

🔑 **So a per-symbol registration neither supersedes nor removes the chain's.** **H2, the
design-killer, is refuted**: the trim's core assumption that chain `1|2048` and per-symbol `2`
can coexist on one instrument holds at the registration layer.

### Unsubscribe works, but NOT instantaneously

Worth carrying into section 3 item 3, because the drift and roll logic unsubscribes symbols
and a naive test will read the lag as a failure. The post-unsubscribe window returned 228,
*higher* than the subscribed window, and the honest reading of that number is that it is
mostly confounded (see below). Checked again several minutes later the ten targets were at
**0** and OGZ6 was absent from the firehose entirely. A final cleanup pass over both bit
values verified **0 residual OGZ6 messages in 45s**, so production is back to its pre-probe
state and nothing was left subscribed.

⚠️ **The bits may matter on the unsubscribe.** A registration made at bits 2 and unsubscribed
at bits 2049 still had three symbols trickling 30s later; unsubscribing at the matching bits
cleared it. `UnsubscribeOptionSymbolsAsync`'s own docstring already says the bits are required
on an unsubscribe. Not proven (the confound below applies), but item 3 should unsubscribe at
the bits it subscribed with rather than assume the value is ignored.

### ⚠️ The methodological failure to carry forward: NO CONTROL, so every RATE comparison is void

Three probes in a row hit the same wall. The global options firehose moved **345/s, then
370/s, then 1,931/s, then 311/s, then 69/s** across roughly forty minutes, a 28x spread. Every
window in this section that compares a per-symbol *rate* to another window's is therefore
uninterpretable, and one of them (`bits2=135` versus `bits2049=61`, which looks like a clean
3x drop) is not evidence of anything. The 5x surge was not caused by the probe: the ten
targets contributed 228 messages of roughly 71,000 extra.

**What survived is exactly the arm that needed no control**, which is the `0 -> N` one:
a guaranteed-zero baseline cannot be inflated by a rising market. Anything designed as a
before/after count should carry a concurrently-measured control set in the same window,
reported as a share rather than a count.

**Consequence: the replace-versus-union question on a per-symbol RE-subscribe at different
bits is INCONCLUSIVE and is deliberately not being re-run.** It is not load-bearing: section 3
item 3 specifies a set diff (subscribe the added, unsubscribe the removed), which never
re-subscribes one symbol at different bits. Re-open it only if that design changes.

### 0(d) is NOT ANSWERABLE off-RTH and is deferred

The whole options firehose produced **1, 4, 0 and 13 trades** in four consecutive windows
totalling roughly four minutes. A per-symbol count of `1 -> 0 -> 0` on that base is noise, not
a zero-direction signal, so constraint 3 under NEXT cannot be discharged tonight in either
direction. **0(d) needs an RTH window**, and it is now confirmatory rather than exploratory:
independence of the two registrations (above) implies the chain's trade delivery survives a
per-symbol registration, and 0(d) checks that implication on a symbol that is actually
trading.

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
