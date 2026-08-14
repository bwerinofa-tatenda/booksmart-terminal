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

## Shipped 2026-08-14 11:14:00Z, by an autoheal rather than by a deploy

The profile change went live without anyone deploying it. `docker-autoheal.jsonl`
records recovery #30: a wedge detected at 11:13:02Z after 493 seconds down, a
`wsl-shutdown` at 11:13:45Z, all eight containers back by 11:14:13Z. That restart
re-read the bind-mounted profiles, which had carried `mode: live` since before
`be3c84e`. `Created` stays 08:26:52Z and `StartedAt` moves to 11:14:00Z, so it is a
restart and the image is untouched at `17a6095-dirty`.

Resolved from inside each running container, which is the measurement that counts
rather than reading the file on disk:

```
booksmart-es  BOOKSMART_PROFILE=config/profiles/es-draft.yaml  mode='live'  signals=4   briefs=2
booksmart-nq  BOOKSMART_PROFILE=config/profiles/nq-draft.yaml  mode='live'  signals=10  briefs=8
              svi/delta/liquidity = None None None on both
```

Criterion 1 is met: both choke points at `bot.py:328-333` are now open for ES and
NQ. **Criterion 2 is not yet observable**, and this is the honest state of it. No
ES or NQ regime transition has occurred since the restart; the last were
2026-08-13 19:31Z (ES) and 17:25Z (NQ), 16 and 18 hours before. The first delivery
should follow the 13:30Z RTH open. Do not read the quiet channel before then as a
failure.

Note for whoever checks: the suppression at `bot.py:328` returns `False` with **no
log line at all**, and the whitelist suppression at `:330` logs only at `debug`.
Neither is visible in container logs at `info`, so resolve the mode from inside the
process; the logs cannot answer this question.

### What will actually appear, by kind

`decide()` (`main.py:754`) takes `(event, now)` and never consults the delivery
mode, so the historical `advisory_sent` flag predicts post-fix delivery exactly.
Decided-to-send rows over the 7 days to 2026-08-14:

| kind | headline | ES | NQ |
|---|---|---|---|
| ONSET | REGIME WATCH | 24 | 19 |
| ESCALATION | TREND CONFIRMED | 4 | 5 |
| VOL_SHIFT | VOL EXPANDED | 1 | 5 |
| FADE, FLAP_RESOLVE | not formatted | 0 | 0 |

Headline mapping at `formatters.py:1226-1245`. The two message types named in the
request are the rare ones: about 5 a week on ES and 10 on NQ, against 24 and 19
REGIME WATCH. Expect the topic to read mostly REGIME WATCH. GC, the reference
topic in the screenshot, runs 62 a week against these 29, so the ES and NQ topics
will stay noticeably quieter than the one the operator was looking at.

## Criterion 2, split and half-proven, 2026-08-14 14:2xZ

Criterion 2 conflated two things that fail for different reasons: *can* the topic
be reached, and *has a real advisory arrived*. Splitting them:

**2a, the delivery path, is PROVEN.** Operator authorised a live-channel test. A
one-shot probe ran inside each running container, loaded the profile from
`BOOKSMART_PROFILE`, resolved the delivery threads and called `_send_to_topic`,
which is the exact call `broadcast_signal_advisory` makes at `bot.py:613`:

```
ES  mode='live'  signals thread 4   group id set  token present  ->  sent True
NQ  mode='live'  signals thread 10  group id set  token present  ->  sent True
```

`_send_to_topic` returns `False` at each of the three suppressions, so a `True`
means it passed the observe check at `:328`, the whitelist check at `:330` and the
bot/group check at `:333`, and Telegram accepted the send to that topic. Both
labelled test messages should be visible in the ES and NQ Signals topics.

The probe deliberately did **not** call `BookSmartBot.start()`. That begins
`updater.start_polling()` at `bot.py:135`, and a second poller on the same token
would fight the live bot for `getUpdates` and could break the three inbound topics.
It attached a bare `telegram.Bot` to `_bot` instead, which exercises the choke
point without an Application.

What this closes that the earlier from-container check did not: the earlier check
resolved `mode` and the thread id and stopped there. Thread ids **4 and 10** had
never been shown to be valid topics for those bots. Briefs prove the token, the
chat id and the send machinery, because they reach threads 2 and 8; they prove
nothing about 4 and 10. That gap is now closed.

### How to tell a quiet topic from a broken one

Measured 2026-08-14 14:3xZ, after a run of ONSET and VOL_SHIFT events all
carrying `advisory_sent=false` made the fix look like it had failed. It had not.
`decide()` declines most candidates **by design**, and without the denominator
the false rows read as a fault. Send rate by kind, 7 days, ES and NQ:

| kind | headline | ES sent/total | NQ sent/total |
|---|---|---|---|
| ONSET | REGIME WATCH | 19/55 (34.5%) | 16/56 (28.6%) |
| ESCALATION | TREND CONFIRMED | 4/8 (50%) | 4/8 (50%) |
| VOL_SHIFT | VOL EXPANDED | 1/36 (2.8%) | 4/35 (11.4%) |
| FADE | not formatted | 0/12 | 0/11 |
| FLAP_RESOLVE | not formatted | 0/56 | 0/62 |

So roughly seven of every ten ONSET events are declined, and VOL_SHIFT almost
always is. **A run of `advisory_sent=false` is the expected state, not evidence
of a second fault.** Five consecutive ONSET declines is a 16% outcome. What
would be evidence of a fault is an `advisory_sent=true` row with nothing in the
topic, because that is a decision to send that the choke point then dropped.

Expected arrival rate is about 2.4 sends per product per day, concentrated in
RTH. Judge silence against that, over hours rather than minutes.

**2b, a real advisory in the topic, is still open**, and it is waiting on the
market rather than on any code. Since the fix went live the only ES or NQ
transition has been `NQU6 FLAP_RESOLVE` at 13:56:10Z, and FLAP_RESOLVE has no
headline in `formatters.py`, so it correctly sends nothing. At roughly four
advisories per product per day, and with the 13:30Z RTH open lost inside Docker
wedge #31, the first real one is simply pending.

## 2b is blocked upstream, and the blocker is the Docker wedges, 2026-08-14 19:5xZ

Re-measured at the end of the session. **2b is still unobserved and the reason is
not in the delivery path.** Since the fix went live at 11:14:00Z:

| instrument | transitions | `advisory_sent` |
|---|---|---|
| ESU6 | 8 | **0** |
| NQU6 | 12 | **0** |
| GCZ6 | 42 | 2 (12:06:03Z ESCALATION, 12:27:04Z ONSET) |

The last ES or NQ transition of any kind is 15:21:03Z, 4.4 hours before this was
written. That looks like an ES/NQ fault until the control is run, and the control
says otherwise: **GC collapsed at the same moment.** GC produced 38 transitions
between 11:14 and 15:21 and only 4 in the 4.4 hours after. The break is at 15:14Z,
which is Docker wedge #32, and three more restarts followed at 16:16, 17:57 and
19:38.

Baseline for the same 15:21 to 19:45 window, so the collapse has a denominator:

| day | ES | GC | NQ |
|---|---|---|---|
| 08-07 | 20 | 20 | 21 |
| 08-10 | 15 | 27 | 12 |
| 08-11 | 4 | 19 | 5 |
| 08-12 | **0** | 27 | **0** |
| 08-13 | 24 | 32 | 12 |
| **08-14** | **1** | **4** | **1** |

GC at 4 against a typical 19 to 32 is the tell. ES and NQ historically run about
60 % of GC's rate, so GC's 4 implies roughly 2.4 expected each and they got 1 each.
**That is within noise, so today's ES/NQ silence is not evidence of a second
ES/NQ-specific fault.** It is the system-wide suppression that follows the wedges.

**Consequence for sequencing: the wedge fix is a prerequisite for proving 2b, not a
separate piece of work.** Zero sendable advisories can be produced while the stack
restarts every 1.7 hours, so waiting longer under current conditions does not
converge. Nothing in the delivery path needs changing and nothing here reopens 2a.

**One genuine asymmetry, unexplained and NOT today's problem.** On 08-12 the window
reads ES 0, NQ 0, GC 27. That is not a system-wide collapse; GC was healthy and both
other products produced nothing. 08-12 is also the worst day in
`docs/live-bar-coverage-2026-08-14.md`, at 44.4 % all-day live bar coverage. Whether
those are the same fault is untested. Flagged so it is not lost, not chased here.
