# ES/NQ Telegram delivery - spec

Operator request, 2026-08-14: *"the nq and es silence fix that too, I want to see vol
messages, trend messages etc coming through in those channels."*

## Completion criteria

1. ES and NQ send to Telegram at all (today only briefs get through).
2. Vol (`svi`) and trend (`delta`) messages reach the ES and NQ channels.
3. `python -m pytest tests -q` green, `python -m ruff check src scripts tests` clean.
4. Each new guard killed by a mutation.

Verification command: `PYTHONPATH=src python -m pytest tests/test_session_profile.py -q`

## What is actually wrong - two independent suppressions

Both live at `telegram/bot.py:328-333`, the single send choke point.

**(1) `mode: observe` drops every send except briefs.** ES and NQ are `observe`;
GC is `live`. `allow_in_observe=True` is granted at three call sites only, all of
them brief broadcasters (`bot.py:663,667,671`). So ES/NQ briefs arrive and
everything else is dropped. This is why "es signals and nq signals are still dark".

`instance.mode` has exactly one consumer: `main.py:3035`, into the bot. Blast
radius of flipping it is Telegram sends and nothing else. Verified by grep.

**(2) Delivery is a whitelist.** `resolve_delivery_threads`
(`products/profiles.py:380-405`) maps any category absent from `delivery.threads`
to `None`, and `None` is dropped at the choke point. All three profiles list only
four categories: `briefs, signals, news, monitoring`. So `svi` and `delta` are
suppressed on **GC too** - flipping `mode` alone delivers neither.

Env cannot fix this: overrides are whitelist-scoped by design, and `.env.prod:143`
records that no `TELEGRAM_*_THREAD_ID` exists at all. Routing is the YAML only.

## Why there is no svi/delta topic to point at

The 2026-07-17 provisioning slimmed the supergroup to 8 topics: Monitoring 1,
ES Briefs 2, ES Signals 4, shared News 6, NQ Briefs 8, NQ Signals 10, GC Briefs 12,
GC Signals 14. Plan decision 13 states the intent: indicator detail was moved out
of Telegram into the shared DB. D68 then recorded the other eleven categories as
"dead scaffolding that emits nothing".

So this request reverses a recorded decision. Creating new forum topics is an
outward-facing change to the operator's live group and would contradict that
decision, so the informational categories are routed to the **product's existing
Signals thread** (ES 4, NQ 10) instead.

That buries nothing: `booksmart_data.signals` has ES newest **2026-08-04** and NQ
newest **2026-07-30**, so those two topics have carried nothing for 10 and 15 days.

## Which categories, and the rule that picks them

Rule: include a category whose rate is bounded by a snapshot loop (600s, so <=6/h,
`main.py:4985,5031`) or measured under ~40/day. Exclude unbounded or measured
firehoses. Rates measured 2026-08-14 over 7 days from the production DB.

| category | rate | in |
|---|---|---|
| `svi` (vol) | snapshot loop, <=6/h | yes |
| `delta` (trend) | snapshot loop, <=6/h | yes |
| `liquidity` | snapshot loop, <=6/h | yes |
| `hedging` | snapshot loop, <=6/h | yes |
| `key_levels` | 19.6/day ES, 36.7/day NQ | yes |
| `absorption` | 0.1/day ES, 1.3/day NQ | yes |
| `uoa` | **798/day ES, 354/day NQ** | no - firehose |
| `large_trades` | unpersisted, unbounded | no - unmeasured |
| `liquidity_marker` | unpersisted, unbounded | no - unmeasured |
| `hedging_0dte`, `signals_staging` | disabled by an explicit id guard | no |

Worst case added to the ES Signals topic: about 590 messages/day.

## Left deliberately alone

- **GC.** Not asked for, and its Signals topic is live (newest signal today), so the
  same change there would bury real signals. `test_profile_delivery_map_is_slim_launch_topology`
  pins GC's four-category map and stays green.
- **`news: fetch`.** The News topic (6) is shared by all three products and GC
  already broadcasts to it. Flipping ES/NQ to `broadcast` would triplicate news.
- **`emission_decision: shadow`.** `enforce` is the mode that blocks
  (`orchestrator.py:1933`); shadow records without blocking, so ES/NQ already emit
  more freely than GC. Flipping it would reduce output, not increase it.

## Steps

1. Red test: assert ES/NQ resolve `mode == "live"` and that the six categories
   resolve to the product's signals thread -> verify: fails now.
2. Edit `config/profiles/es-draft.yaml` and `nq-draft.yaml` -> verify: test green.
3. Mutate each guard -> verify: each mutation kills the test.
4. Full suite + ruff -> verify: green and clean.
5. Decision-log row, then commit path-scoped and push.

Config shipping: `./config:/app/config` is a bind mount, so this is live on a
container restart. No image rebuild needed.
