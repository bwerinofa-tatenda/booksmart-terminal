# Option-subscription strike-band trim - implementation report

Written 2026-09-02, closing the implementation of `tasks/options-strike-trim-2026-08-31.md`.
The plan stays the design authority; this report is what a deployer and a cold reader need.
The decision record is **D498**, and the item-1 deploy coupling is **D495**.

Status: **all three code items are committed, both gates are green, and the Python half is not
deployed.** The bridge half went live on 2026-09-01T21:20Z.

---

## 1. What the change does

GC streams roughly 2,400 option strikes across 11 expiration roots, and that is about 73% of all
feed messages. BBO is 99.99% of the option traffic. The analytics read quotes from a few dozen
strikes around spot, so the chain was paying for quotes on every strike to use them on a handful.

The trim splits the subscription into two layers:

| Layer | Template | Bits | Covers |
|---|---|---|---|
| Chain | 105 (`RequestMarketDataUpdateByUnderlying`) | `1\|2048` = LAST_TRADE, OPEN_INTEREST | every strike on the root |
| Strike | 100 (`RequestMarketDataUpdate`) | `2` = BBO | the in-band band only |

Trades and open interest still arrive for the whole chain, so the UOA tap and the
session-volume/OI ratio are unaffected. Quotes arrive only where they are read.

## 2. What shipped

| Item | Red | Green | Notes |
|---|---|---|---|
| 3 items' command plumbing | `98ac91af` | `342d568a` | `subscribe_options_symbols` / `unsubscribe_options_symbols` on `CommandListener.cs` |
| 2. Bridge registry | `98477896` | `65218f75` | `_optionSymbolSubs` keyed `symbol:exchange`, survives `ClearAll()`, replayed from `BeginSessionAsync` |
| 2. Replay guard | - | `6b94c499` | added because a mutant survived; see §5 |
| 1 + 3. Python | `10b96db8` | `6d958ff1` | chain bits unconditional, `_bridge_symbol_subs`, drift diff, both-layer replay, roll teardown |
| Record | - | `434c070d` | D498 |

Gates at the close: full suite **7,290 passed, 1 skipped**; `python -m ruff check --no-cache src
scripts tests` clean; bridge suite **276 passed** in the `mcr.microsoft.com/dotnet/sdk:8.0`
container.

## 3. The deploy contract

**The deploy order is the rollback.** This item is deliberately excluded from the batched deploy
window of the 2026-09-01 ruling, because folding it into a multi-commit recreate deletes the
rollback path.

1. **Bridge first.** Done: `5f29deb4`, deployed 2026-09-01T21:20Z, container created 21:14:45Z,
   0 restarts, connected to Rithmic. `git merge-base --is-ancestor 342d568a 5f29deb4` exits 0.
2. **Python second.** Not deployed. Ships from the peer session (D480). `src/` is baked into the
   image, so it needs a rebuild.

Between the two, production runs the new bridge command surface with nothing sending to it. That
is inert by construction, not a half-state.

**What breaks if the order is reversed.** Python now sends `update_bits` on the chain
unconditionally, where before it sent the field only for the trade-only tap. A bridge that
predates the field ignores it and resolves its own default, which is the full chain including
BBO, so the trim silently does nothing. A bridge that has the field but not the per-symbol
registry serves the band until the first Rithmic socket reconnect and then loses it, with every
liveness check still green. Neither failure is loud. The first is a no-op and the second is a
quote blackout.

## 4. Acceptance criterion, written before the deploy

State these before recreating, so the close is a binary check rather than a narrative:

1. **Feed volume falls.** Option BBO messages per minute should drop by roughly the ratio of
   in-band strikes to streaming strikes, which is two orders of magnitude. Read it off the bridge
   message counters, not off `last_tick_age`, which cannot see this.
2. **In-band quotes keep arriving.** `NatsOptionsFeed.quote_count` stays non-zero and the chain
   snapshot's `spot_source` stays `live`. A count that falls to zero means the band emission is
   not reaching the bridge.
3. **GEX and greeks still compute.** The options dimension must not go DEFER. This is the failure
   the deploy order exists to prevent, so check it explicitly rather than inferring it from a
   healthy feed.
4. **The band tracks spot.** After 60 minutes, the subscribed strike set should have moved if spot
   moved more than half the strike band. A set that never changes means the drift diff is not
   running.

Criterion 3 is the one that decides a rollback.

## 5. Two findings worth carrying

**A replay call site with nothing driving it is invisible to a green suite.** The bridge mutation
matrix deleted `ResubscribeOptionSymbolsAsync` from `BeginSessionAsync` and every test still
passed. The whole registry could go inert with no signal at all, which is precisely the defect
the registry exists to prevent. It was pinned rather than recorded as an accepted survivor:
`BeginSession_ReplaysThePerSymbolOptionRegistry` arranges through the public API on a capturing
`SubscriptionManager` and swaps it in by reflection, because the connection's own `SendFrameAsync`
returns silently on a closed socket and can therefore observe nothing itself.

The identical exposure on `ResubscribeByUnderlyingAsync` and `ResubscribeFuturesAsync` is
pre-existing and was left alone under minimal blast radius. It is real: the same one-line deletion
would silence a chain replay just as quietly. The new test shows the seam that would pin it.

**The `test_hygiene` hook (D497) found a hole, not just a style violation.** It refused the Python
red commit for three asserts reading `._bridge_symbol_subs`. Rewriting them to assert through the
seam turned one of them into `test_leaves_nothing_for_a_later_restart_to_replay`, and that arm is
the only thing in the suite that catches a contract roll which sends its unsubscribes and then
keeps the registry. The original private-state assert would have caught it too, but only the seam
version says why it matters, which is that a surviving registry replays expired strikes at the
next bridge restart. The pragma was available and was not used.

## 6. What is not done

- **Step 0(c)**, the ~1,300 additive subscriptions, stays held for the operator's explicit word.
- **Step 0(d)** needs an RTH window, because off-RTH trade volume cannot answer it. It is
  confirmatory and does not gate the deploy.
- **The deploy itself** is not mine (D480).
- ⚠️ **THE PACKAGE-CLOSE REVIEW IS OWED AND WAS NOT RUN.** This is a whole-plan close on the
  live options path, which is the blast radius that calls for the two-model `opus-reviewer`
  council rather than a phase review. It was not dispatched because this session carries a
  standing instruction not to call subagents unless the operator asks. **Recording it rather
  than letting a green inner loop stand in for it**: the mutation matrices say the guards are
  load-bearing, and they cannot say the design is right or that something is missing. Ask for
  the council before the Python half deploys, or accept the gap deliberately.
