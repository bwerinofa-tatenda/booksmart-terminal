# ES/NQ Telegram delivery - spec

Operator request, 2026-08-14: *"the nq and es silence fix that too, I want to see vol
messages, trend messages etc coming through in those channels."*

Clarified the same day with a screenshot of the **GC Signals** topic, captioned
*"My mistake I meant this for es and nq"*. That fixes the referent, and it is not
what the first draft of this spec assumed. The messages wanted are:

```
⚡ REGIME WATCH - LONG side (30m)
NOT A SIGNAL - conditions aligned; watching for a setup
TREND CONFIRMED (30m) SHORT - late-entry caution
VOL EXPANDED (30m) - expect displacement
```

So "vol messages" means **VOL EXPANDED** and "trend messages" means **TREND
CONFIRMED**. All three are regime-transition advisories from
`format_regime_watch_advisory` (`telegram/formatters.py:1201-1245`), and they are
not the `svi` / `delta` indicator snapshot categories, which is what the first
draft read them as. See `tasks/lessons.md`, 2026-08-14.

## Completion criteria

1. ES and NQ send to Telegram at all (today only briefs get through).
2. REGIME WATCH / TREND CONFIRMED / VOL EXPANDED reach the ES and NQ Signals topics.
3. `python -m pytest tests -q` green, `python -m ruff check src scripts tests` clean.
4. Each new guard killed by a mutation.

Verification command: `PYTHONPATH=src python -m pytest tests/test_session_profile.py -q`

## What is wrong: one suppression, not two

`telegram/bot.py:328-333` is the single send choke point and it drops a message
for either of two reasons. Only the first one applies here.

**`mode: observe` drops every send except briefs.** ES and NQ are `observe`; GC is
`live`. `allow_in_observe=True` is granted at three call sites only, all of them
brief broadcasters (`bot.py:663,667,671`). So ES/NQ briefs arrive and everything
else is dropped. That is the whole of "es signals and nq signals are still dark".

`instance.mode` has exactly one consumer: `main.py:3035`, into the bot. Blast
radius of flipping it is Telegram sends and nothing else. Verified by grep.

**The whitelist is the second reason a send can be dropped, and it is not in play.**
`resolve_delivery_threads` (`products/profiles.py:380-405`) maps any category
absent from `delivery.threads` to `None`, and `None` is dropped. But the advisory
path addresses `signals`, which all three profiles already whitelist:

```
_handle_regime_transition        main.py:757-759   broadcast(format_regime_watch_advisory(...))
  wired                          main.py:4678      broadcast=bot.broadcast_signal_advisory
  subscribed unconditionally     main.py:4691      event_bus.subscribe(RegimeTransition, ...)
broadcast_signal_advisory        bot.py:610-613    -> self.signals_thread_id
```

ES resolves `signals` to 4 and NQ to 10 today. So `mode: live` is necessary and
sufficient, and no whitelist change is required.

## The measurement that settles it

The generator is product-agnostic and already running. `advisory_sent` records the
step-1 decision to send (docstring `main.py:746-748`), so a `true` row is a send
that was decided and then dropped at the choke point.

`booksmart_data.regime_transitions`, 7 days to 2026-08-14:

| instrument | transitions | advisory_sent | per day |
|---|---|---|---|
| ESU6 | 188 | 29 | 4.1 |
| NQU6 | 193 | 29 | 4.1 |
| GCZ6 | 450 | 62 | 8.9 |

Daily over the last four days, ES 6/8/3/3 and NQ 6/5/4/4, so production is steady
rather than bursty and there is no second fault behind the silence. Expect roughly
four of these per product per day once `live` ships.

## Which categories

The four GC already routes, unchanged: `briefs`, `signals`, `news`, `monitoring`.
The other eleven stay suppressed on all three products.

The first draft of this spec proposed whitelisting six of them (`svi`, `delta`,
`liquidity`, `hedging`, `key_levels`, `absorption`) onto the Signals topic, at a
measured worst case of about 590 messages/day. That was scope invented on the
misreading: it would have reversed plan decision 13 and D68, which deliberately
moved indicator detail out of Telegram into the shared DB, and it would have
delivered none of the three messages actually asked for that `mode: live` does not
already deliver. It is reverted. `tests/test_session_profile.py` now asserts all
eleven resolve to `None`, so re-adding one silently is a failing test.

## Left deliberately alone

- **GC.** Already `live` and already delivering these advisories; that topic is the
  reference the operator pointed at.
- **`news: fetch`.** The News topic (6) is shared by all three products and GC
  already broadcasts to it. Flipping ES/NQ to `broadcast` would triplicate news.
- **`emission_decision: shadow`.** `enforce` is the mode that blocks
  (`orchestrator.py:1933`); shadow records without blocking, so ES/NQ already emit
  more freely than GC. Flipping it would reduce output, not increase it.

## Steps

1. Red test: assert ES/NQ resolve `mode == "live"` -> verify: fails now.
2. Edit `config/profiles/es-draft.yaml` and `nq-draft.yaml` -> verify: test green.
3. Mutate each guard -> verify: each mutation kills the test.
4. Full suite + ruff -> verify: green and clean.
5. Decision-log row, then commit path-scoped and push.

Config shipping: `./config:/app/config` is a bind mount, so this is live on a
container restart. No image rebuild needed for the profile change.
