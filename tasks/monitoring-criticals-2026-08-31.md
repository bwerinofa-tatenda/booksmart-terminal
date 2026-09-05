# Monitoring criticals - WARNING tier, alert fidelity, critical-events topic

Plan and investigation record, 2026-08-31. The implementation below is FOLDED INTO THIS PLAN
by operator ruling of the same day (no implementation at Fable max; see
`tasks/operator-rulings.md`, 2026-08-31). The implementer is **Opus 5 at `high`**, per the
standing routing. Every design decision is locked; the implementer executes §5, runs §6 and §7,
and closes §8. Stop-on-gap: a contradiction between this plan and the tree is surfaced, not
filled with judgment.

**Effort: `high` end to end, and no pause is expected in this plan.** Operator instruction
2026-09-01 is to STOP and hand back for an effort change whenever work meets the `xhigh`
escalation bar. Nothing here does: no trading-emission path, no schema migration, no
concurrency or ordering discipline, no irreversible data operation. The single edit that could
silently break an existing CRITICAL is §5.1(b), the per-rule state keying, because it rewrites
the state lookup every rule shares; it is pinned by mutation 4 and by the two coexistence tests,
and it is a lookup change inside one already-serialised evaluation loop, not a concurrency
change. Watch it; do not escalate for it.

## STATUS

- **STATUS:** COMPLETE in the tree. §5 green, §6 gates pass, §7 ten of ten mutants killed, §8
  closed. NOT DEPLOYED, and the profile YAML is not written (§9). ⚠️ **Both now ride the
  BATCHED deploy window, from THIS session** (operator ruling 2026-09-01, which reverses
  D480's routing); manifest at `tasks/deploy-batch-2026-09-01.md`.
- **LAST UPDATED:** 2026-09-01, at the close. Implemented at Opus 5 `high` per the operator
  instruction of the same day; no `xhigh` pause was needed, as the effort checkpoint above
  predicted.
- **DONE:**
  - `6fa71714` - `tasks/feed-latency-2026-08-31.md`, the feed-delay investigation (closed).
  - `a4663b2e` - 19 tests across 4 files, committed alone (red-before-green). Measured
    2026-09-01: **16 fail, 3 pass vacuously** (§4), corrected in this file at `cb59b34c`.
  - `e64e849a` - the record corrected: "chat" always meant the topic, and the separate-chat
    reading was mine rather than a change of requirement.
  - `90d20640` - the three bot arms re-pointed at the topic design, committed STILL RED.
  - `f9344157` - green: all of §5. Full suite **7,196 passed, 27 skipped in 586.69s**;
    `ruff check --no-cache src scripts tests` clean.
  - `90dc7ff6` - **D485** (WARNING tier plus per-rule alert state) and **D486** (critical-topic
    routing, product tag, options reason) allocated in `docs/work-inventory.md`.
  - `tasks/monitoring-criticals-impl-report.md` - the implementer report: gates, the mutation
    table, the two record corrections, and what is owed to whom.
- **NEXT:** nothing in this plan. The two remaining items are §9 and neither is the
  implementer's: the rebuild and recreate (THIS session, in the batched window of the
  2026-09-01 ruling, off-RTH, `.env.prod` staged-deploy check first), then
  `monitoring_critical: 24088` into
  `config/profiles/{gc,es-draft,nq-draft}.yaml` STRICTLY AFTER that image is live. Until both
  land, CRITICALs flow to the monitoring topic through the fallback, which is the designed ship
  state.
- **DECIDED:** (all mine, ratified where noted; per D298 they stay mine)
  1. WARNING tier on `bridge.feed_age_seconds`: floor 60s exclusive, sustain 120s, silent
     above the 180s CRITICAL line (operator approved the tier; the numbers are mine, §3).
  2. Per-rule alert state via an optional `"id"` on a rule; existing rules unchanged.
  3. CRITICALs route to the critical-events TOPIC, thread 24088 of the one supergroup, via a
     new `monitoring_critical` delivery category; mandatory fallback to the monitoring thread
     when unset. AMENDED 2026-08-31: the operator's link `t.me/c/4419477368/24088` carries the
     existing supergroup's internal id - a forum topic - and the operator confirmed the topic
     is what "chat" meant from the start. The requirement never moved; the separate-chat
     design (`monitoring_chat_id` consumption, `_send_to_topic` chat routing) was MY reading
     of the word, is superseded, and the three red bot tests that pinned it get re-pointed
     first (section 4).
  4. The options-down alert carries its reason; every monitoring alert carries the product tag.
  5. D-rows are allocated AT CLOSE by the implementer (§8), not pre-allocated here.
  6. Nothing in this scope recreates a container. ⚠️ **AMENDED 2026-09-01: the deploy ships
     from THIS session, in one batched window, which reverses D480's routing.**
  7. The option-subscription trim (§2.3) is ratified and has its own plan,
     `tasks/options-strike-trim-2026-08-31.md`. Separate implementer dispatch; not this scope.
- **OPEN:**
  - Operator: the Rithmic email (draft at `tasks/feed-dark-2026-08-20.md:784`; operator said
    on 2026-08-31 they will send it the next day, so 2026-09-01).
  - The topic id goes into the profile YAMLs only AFTER the rebuilt image is live (section 9;
    the strict parser makes the other order a crash loop).

## 1. What this closes

Operator message 2026-08-31: lever 4 approved (a WARNING tier under the 180s feed-age
CRITICAL, because the 81s episode that day paged nothing and was caught by eye); a
critical-events-only Telegram destination, because the monitoring channel is cluttered (the
operator wrote "chat", and later confirmed it means the topic below); and the
"Options feed down" CRITICAL investigated - which feed, why, and the message should say which.
Alert delivery itself was confirmed working by the operator ("the critical alerts came
through so no bug there").

Operator message later the same day: the destination exists, link
`t.me/c/4419477368/24088`, all three bots added. `4419477368` is the existing supergroup's
internal id (`-1004419477368`), so that link is thread 24088 of the same group - a forum
topic. The operator then confirmed the topic is what "chat" meant from the start, so the
requirement never changed; the separate-chat design was my reading of the word. The routing
design below is amended to thread routing, which is simpler (no `_send_to_topic` change at
all).

## 2. Options-feed-down: root cause (investigation record)

**The alert is structurally always GC.** Only `NatsOptionsFeed` (the Rithmic path) implements
`current_options_status`, so only GC exports the `options.connected` metric; the CBOE feed
behind ES and NQ never can. That is why the message never says which feed - there is only one
that can fire it, and the template names nothing.

**Friday 2026-08-28, log-confirmed sequence.** Gold fell $106.75. At 16:31:19Z a drift
re-subscription triggered chain re-discovery (`list_options` through the bridge, over the same
backlogged WSS flow - feed backlog 1,031-1,600s at the time). Discovery exceeded
`_DISCOVERY_TIMEOUT_SECONDS = 150.0`. At 16:33:49Z the feed fell back to the cached chain
(0.2 days old), set `_cached_chain_age_days`, and `current_options_status` went False with
reason "Serving cached options chain, 0.2 days old". The monitoring rule fired CRITICAL
"Options feed down" - the template discards the reason and names no product - and the state
held until the Sunday reopen, because nothing retries discovery while a cached chain is being
served. **Option quotes streamed normally throughout**: the outage was chain metadata
freshness, not data. Same root cause as the feed-latency backlog (one loss-capped WSS flow;
`tasks/feed-latency-2026-08-31.md`).

**Ruled out:** a Telegram delivery bug (operator confirmed arrival); the ES/NQ CBOE feed
(cannot fire this alert); a quote-stream outage (quotes flowed); a bridge disconnect (status
STREAMING, heartbeats normal).

**Recommended, not scoped here:** a periodic discovery retry while serving a cached chain
(today the state self-heals only on the next natural re-subscription); bridge-side option-BBO
conflation; the NQ event-loop stalls deserve their own diagnosis.

✅ **The retry is DONE, and the premise in that first clause was wrong in a way worth keeping
visible.** A `_discovery_retry_loop` already existed. It did not need writing; it needed to stop
treating a served cache as recovery, which it did at all three of its decision points because a
cached chain populates the same count and symbols a first-hand one does. **So "nothing retries"
was the right symptom with the wrong cause**, and reading the sentence as scoping would have
produced a second loop beside the working one. Root cause, the rejected alternatives, and the
mutation record: **D487**. The other two recommendations stand as written.

### 2.3 Option-subscription scope (the Q2 record)

Measured on the wire 2026-08-31: 2,669 distinct quoting GC option symbols across 11 expiration
roots, ~73% of all feed messages, while Python tracks 1,280 strikes (the ±$200 band).
`subscribe_options_underlying` is a template-105 chain subscribe per root+expiry with NO strike
filter, so roughly 1,400 streamed strikes are paid for and discarded on arrival. Subscribing by
strike range would cut about half the options load with zero analytics loss (the analysts and
GEX consume the monthly and week-1 quotes inside the band; UOA reads trades, unaffected).
Ratified by the operator on 2026-08-31 ("ill go with your recommendation") and planned at
`tasks/options-strike-trim-2026-08-31.md`. Still NOT part of this plan's implementer scope.

## 3. The WARNING calibration (locked)

Eight days of `bridge.feed_age_seconds` samples (values < 50000): 45-60s: 93; 60-90s: 157;
90-180s: 209; >180s: 4,165. Worst measured self-recovering spike: 83.6s (so amplitude alone
cannot separate a real episode from a transient; the 120s sustain is what does). The unpaged
2026-08-31 episode held ~81s for ~25 minutes. Hence: floor 60 (exclusive, below the spike),
sustain 120, ceiling 180 (above the line the CRITICAL owns the page; one episode, one page).

## 4. The red state (committed, `a4663b2e`)

19 tests. **16 fail today and 3 pass, measured 2026-09-01** (`PYTHONPATH=src python -m pytest`
over the four files: 16 failed, 212 passed).

⚠️ **The 3 that pass are the no-false-fire arms and they pass VACUOUSLY**, because no WARNING
rule exists yet, so nothing can fire wrongly:
`test_a_transient_spike_stays_silent`, `test_the_floor_is_exclusive`, and
`test_the_status_cadence_baseline_stays_silent` (all in
`tests/integration/test_monitoring_feed_age_warning.py`). They carry no evidence until §5
lands and become load-bearing only then; mutation 2 in §7 is what proves they are killable
rather than decorative. Do not read their green as coverage before the rule exists.

The 16 red ones, each red for its stated missing behaviour:

- `tests/integration/test_monitoring_feed_age_warning.py` (new) - the tier itself, the unpaged
  episode, no-false-fire, and the two-rules-one-key coexistence (per-rule sustain clock and
  cooldown). Its module docstring carries the collision hazard.
- `tests/test_monitoring.py` - the options alert carries the reason; the alert header names
  the active product; `_deliver_alert` passes `severity` to the bot.
- `tests/test_telegram_formatters.py` - `format_monitoring_alert(..., instrument="GC")`
  renders `<b>GC MONITORING ALERT - CRITICAL</b>`.
- `tests/test_telegram_bot.py` - three tests, committed against the superseded CHAT design
  (`monitoring_critical_chat_id`, asserting no `message_thread_id`). **The implementer's
  first commit, still red, re-points them at the topic design:** ctor kwarg becomes
  `monitoring_critical_thread_id=24088`; the CRITICAL test asserts the send lands on the
  group chat with kwargs `message_thread_id == 24088`; the WARNING-stays-put and
  nothing-configured-falls-back tests keep their meaning under the renamed kwarg. Same
  commit fixes the one-word docstring in
  `tests/integration/test_monitoring_feed_age_warning.py` ("critical chat" becomes "critical
  topic"). Red-before-green is preserved: the re-pointed tests still fail until 5.3 lands.

Wording constraints the templates must satisfy (test filters): the WARNING template must
contain "late" and must NOT contain "behind the market" or "FEED STALE" (the CRITICAL filters
key on those; a WARNING matching them makes the no-false-fire asserts vacuous).

## 5. Green implementation (the code, folded)

Line numbers are hints measured 2026-08-31; anchor on the identifiers. No emoji in code.
Comment blocks cap at 3 lines (`scripts/comment_budget.py` on the pre-commit hook); the record
lives here and in the D-rows, the comment cites and stops.

### 5.1 `src/booksmart/monitoring/service.py`

**(a) The rule.** Append after the existing `bridge.feed_age_seconds` CRITICAL rule (the one
whose template starts "FEED LAGGING", near :144-158):

```python
{
    # WARNING tier under the 180s CRITICAL: >60s sustained 120s, silent
    # above the ceiling where the CRITICAL owns the page. Calibration and
    # the Dnnn row: tasks/monitoring-criticals-2026-08-31.md section 3.
    "id": "bridge.feed_age_seconds.warning",
    "key": "bridge.feed_age_seconds",
    "op": "gt",
    "value": 60,
    "ceiling": 180,
    "severity": "WARNING",
    "sustain": 120,
    "template": (
        "Feed running {value:.0f}s late and holding. Ticks still arrive; "
        "prices are going stale. Under the 180s critical line."
    ),
},
```

(DONE at the close: the shipped comment cites **D485** in place of the section pointer.)

**(b) Per-rule state.** In `_evaluate_thresholds` (:1080-1139), resolve once per rule:

```python
state_key = rule.get("id", key)
```

and use `state_key` for every `_alert_state` and `_alert_cooldown` access in the loop (the
arm/elapsed reads, the fire-time delete, the cooldown stamp, and the not-violated pop).
`_last_threshold_values` stays keyed by the raw `key` (it is per-metric). The
`options.connected` market gate that pops the raw key is untouched - that rule carries no
`"id"`, so `state_key == key` there.

**(c) The ceiling.** After `violated` is computed for a rule:

```python
ceiling = rule.get("ceiling")
if violated and ceiling is not None and value > ceiling:
    violated = False
```

**(d) The options reason.** In the fire block, after `message` is formatted from the template:

```python
if key == "options.connected" and self._last_options_status_message:
    message = f"{message}: {self._last_options_status_message}"
```

In `_collect_options_metric` (:715-726) the status tuple's message is currently unpacked as
`_message` and discarded; rename it `message` and store:

```python
self._last_options_status_message = None if connected else (message or None)
```

Initialise `self._last_threshold_values`' neighbour near :380-387:
`self._last_options_status_message: str | None = None`.

**(e) Severity through to the bot.** The fire path and `_safe_alert`/`_deliver_alert`
(:1143-1169) thread the rule's severity: `_safe_alert(message, severity=rule["severity"])`,
with `severity: str = "CRITICAL"` as the default on both so every existing caller keeps its
behaviour. Delivery goes through one new helper:

```python
async def _send_monitoring_alert(self, severity: str, text: str) -> None:
    rendered = format_monitoring_alert(severity, text, instrument=_active_product_id())
    await self._bot.broadcast_monitoring(rendered, severity=severity)
```

with a module-level resolver (it must call the `get_active_product` name already imported at
:28, so the test patch target `booksmart.monitoring.service.get_active_product` lands):

```python
def _active_product_id() -> str | None:
    # get_active_product raises with no registered provider (unit tests,
    # early boot); an untagged alert beats a crashed monitoring cycle.
    try:
        return get_active_product().product_id
    except Exception:
        return None
```

`_deliver_alert` keeps its other duties and delegates the send to the helper.

**(f) Market-closed pop.** The closed-market block (:529-544) pops a list of metric keys
including `bridge.feed_age_seconds`; add `"bridge.feed_age_seconds.warning"` to it, so a
clock armed before a halt cannot shorten the sustain after it.

### 5.2 `src/booksmart/telegram/formatters.py`

`format_monitoring_alert` (:1421-1433) gains a keyword-only `instrument: str | None = None`.
When truthy the bolded header becomes `f"{instrument} MONITORING ALERT - {upper}"`; otherwise
unchanged. Glyphs untouched (they are product output and pinned by tests).

### 5.3 `src/booksmart/telegram/bot.py`

- Ctor (:51): new param `monitoring_critical_thread_id: int | None = None`, stored.
- `_send_to_topic` is UNTOUCHED. The topic lives in the same supergroup, so the existing
  thread routing already does everything; the chat-id parameter the original red tests
  pinned is dropped with them.
- `broadcast_monitoring` (:677-678) becomes:

```python
async def broadcast_monitoring(self, text: str, *, severity: str | None = None) -> None:
    if severity == "CRITICAL" and self.monitoring_critical_thread_id:
        await self._send_to_topic(self.monitoring_critical_thread_id, text)
        return
    await self._send_to_topic(self.monitoring_thread_id, text)
```

Heartbeats call it with no severity and stay in the monitoring thread by construction.

### 5.4 `src/booksmart/main.py`

The `BookSmartBot(...)` construction (anchor `group_id=instance.delivery.chat_id`,
~:3394-3426): add `monitoring_critical_thread_id=delivery_threads["monitoring_critical"],`
next to the existing `monitoring_thread_id=delivery_threads["monitoring"]` kwarg (:3415).
`resolve_delivery_threads` iterates `DELIVERY_CATEGORIES` (profiles.py:389), so the key
exists the moment 5.5 registers the category, and is `None` until a profile whitelists it.

### 5.5 `src/booksmart/products/profiles.py`

Add the 16th delivery category to `_CATEGORY_ENV` (:46-71), next to `"monitoring"`:

```python
"monitoring_critical": ("TELEGRAM_MONITORING_CRITICAL_THREAD_ID",),
```

That is the whole change here. `DELIVERY_CATEGORIES` is `tuple(_CATEGORY_ENV)` (:72) and
`resolve_delivery_threads` iterates it (:389), so the key appears in every resolved map,
`None` until a profile whitelists it - which is the fallback ship state. No test pins the
category count (`tests/test_session_profile.py:229` asserts set-equality against the same
tuple), so nothing breaks; update the `:46` comment ("The 15 canonical delivery
categories...") and the AGENTS.md sentence "defines 15 delivery categories" in the same
commit. `monitoring_chat_id` stays exactly as it is today: parsed, unconsumed,
forward-compat.

## 6. Gates

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expect the 16 reds to go green, the 3 vacuous passes to stay green for a real reason now,
and nothing else to move. The editable install points at the
sibling repo, so the `PYTHONPATH=src` is load-bearing. One green commit for all of §5,
path-scoped (`git commit --only -m ... -- <paths>`, `-m` BEFORE `--`); the peer session
shares this tree and currently holds an uncommitted `frontend/src/features/chart/engine/
ChartEngine.test.ts` - do not sweep it.

## 7. Mutation passes (pin-the-defect; apply, kill, revert byte-identical, report)

Restore by `Edit`, never `git checkout --` (line-ending flips); `git status --porcelain -- src
tests` must print nothing between mutants.

1. Rule `value` 60 -> 30 (kills `test_calibrated_as_ruled`).
2. `sustain` 120 -> 0 (kills `test_a_transient_spike_stays_silent`).
3. `"ceiling"` key removed (kills `test_silent_above_the_critical_line` and
   `test_a_critical_episode_pages_once_at_critical`).
4. `state_key` -> bare `key` (kills the coexistence tests: the CRITICAL's not-violated branch
   pops the WARNING's clock, and the shared cooldown gags the escalation).
5. The market-closed warning pop removed (kills `test_market_close_clears_the_warning_clock`).
6. `broadcast_monitoring` routing condition inverted or removed (kills the three bot tests).
7. The options reason append removed (kills `test_options_down_alert_carries_the_reason`).
8. The instrument tag removed (kills the formatter and header tests). ⚠️ **SPLIT AT RUN TIME
   into 8a and 8b, because the tag crosses two files and either half alone certifies half a
   guard**: 8a drops it at the service call site (kills the header test only), 8b drops the
   header branch inside the formatter (kills the formatter test only).
9. The fallback removed, i.e. CRITICAL with no topic configured sends nowhere (kills the
   re-pointed fallback test).

## 8. Close

1. Allocate the next two `Dnnn` in `docs/work-inventory.md` (grep the highest `**Dnnn**`;
   D483 as of 2026-08-31; commit the append path-scoped immediately). Row A: the WARNING tier
   plus per-rule alert state (§3 calibration, the 83.6s spike, the unpaged 81s episode).
   Row B: the critical-topic routing (CRITICALs to thread 24088 via the new
   `monitoring_critical` delivery category, mandatory fallback, heartbeats and WARNINGs stay
   put). Both recorded per D298 as *operator went with a decision I recommended*.
2. Update this STATUS block as work lands (every state-changing step, not at the end), commit
   with the step.
3. Write `tasks/monitoring-criticals-impl-report.md` (gates output, mutation tally, anything
   found off-plan) and push.

## 9. Activation (the batched window; nothing here is the implementer's)

- Code half: image rebuild + recreate, off-RTH. ⚠️ **AMENDED 2026-09-01: this rides the ONE
  BATCHED WINDOW and ships from THIS session, reversing D480's routing.** It is not deployed
  on its own, so the acceptance read below is one row of
  `tasks/deploy-batch-2026-09-01.md` rather than a deploy of its own. Before any recreate, the
  `.env.prod` staged-deploy check (D340/D305).
- Topic half: DONE by the operator on 2026-08-31 (topic 24088 created, all three bots in).
  ✅ **YAML half CLOSED 2026-09-05, and it had been the live defect for four days: the operator
  reported the topic still dark and the key was absent from all three profiles.** `563760be`
  writes `monitoring_critical: 24088` under `delivery.threads` in
  `config/profiles/{gc,es-draft,nq-draft}.yaml`; `82638ac6` is the red test that precedes it.
  The ordering gate below was checked before the edit, not after: the deployed image
  (2026-09-04T17:47:43Z) carries the category, `monitoring_critical in DELIVERY_CATEGORIES`
  is `True` at 16 members. Activated by a restart of the three products at 23:39Z, off-market,
  all three back up clean and booted on the new file. End to end: one message per product sent
  to 24088 through the raw Bot API, OK on all three (ids 28453, 28454, 28455), which is the
  only check that could have caught the bots not being in the topic. Recorded as **D510**.
  **THE ORDER IS LOAD-BEARING: that YAML edit lands strictly AFTER the rebuilt image is
  live.** `_parse_delivery` is STRICT (profiles.py:247-251): an unknown thread category
  raises `ValueError` at profile load. `config/` is a live bind mount and a watchdog
  restarts processes, so writing the key while the deployed image predates 5.5 crash-loops
  all three products on their next process start - the same shape as the 2026-08-14
  `{{svi_gate}}` incident. After the image is live, the edit is read on each process's next
  start (read once and cached, per the mount rules). Until both halves land, CRITICALs keep
  flowing to the monitoring thread (the fallback).
- A classifier refusal on any of this is a retryable event; count attempts, report the count,
  build no theory.
