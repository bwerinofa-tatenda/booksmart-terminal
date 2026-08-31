# Monitoring criticals - WARNING tier, alert fidelity, critical-events chat

Plan and investigation record, 2026-08-31. The implementation below is FOLDED INTO THIS PLAN
by operator ruling of the same day (no implementation at Fable max; see
`tasks/operator-rulings.md`, 2026-08-31). The implementer is **Opus 5 at `high`**, per the
standing routing. Every design decision is locked; the implementer executes §5, runs §6 and §7,
and closes §8. Stop-on-gap: a contradiction between this plan and the tree is surfaced, not
filled with judgment.

## STATUS

- **STATUS:** red phase committed and pushed; green phase PLANNED, not started, not dispatched.
- **LAST UPDATED:** 2026-08-31, at the fold.
- **DONE:**
  - `6fa71714` - `tasks/feed-latency-2026-08-31.md`, the feed-delay investigation (closed).
  - `a4663b2e` - 19 red tests across 4 files, committed alone (red-before-green). The suite
    is RED BY DESIGN from this commit until §5 lands: 19 failures, all in the four files named
    in §4. Peer session: these reds are this plan's, not yours.
  - this file - the folded green design plus the options-feed-down investigation record.
- **NEXT:** dispatch the implementer. NOT dispatched - the operator gates the spend. When
  dispatched: Opus 5, effort `high`, scope = §5-§8 of this file at the commit that landed it,
  report path `tasks/monitoring-criticals-impl-report.md`; `ls` that path to see whether a
  dead agent left anything behind.
- **DECIDED:** (all mine, ratified where noted; per D298 they stay mine)
  1. WARNING tier on `bridge.feed_age_seconds`: floor 60s exclusive, sustain 120s, silent
     above the 180s CRITICAL line (operator approved the tier; the numbers are mine, §3).
  2. Per-rule alert state via an optional `"id"` on a rule; existing rules unchanged.
  3. CRITICALs route to a dedicated Telegram chat via the profile `delivery.monitoring_chat_id`,
     with mandatory fallback to the monitoring thread when unset (operator asked for the chat;
     the routing semantics are mine).
  4. The options-down alert carries its reason; every monitoring alert carries the product tag.
  5. D-rows are allocated AT CLOSE by the implementer (§8), not pre-allocated here.
  6. Deploys ship from the peer session (D480); nothing here recreates a container.
- **OPEN:**
  - Operator: create the critical-events Telegram chat, add the three bots, provide the chat id.
  - Operator: the Rithmic email (draft at `tasks/feed-dark-2026-08-20.md:784`).
  - Operator: the option-subscription scope trim (§2.3) - recorded, not scoped.

## 1. What this closes

Operator message 2026-08-31: lever 4 approved (a WARNING tier under the 180s feed-age
CRITICAL, because the 81s episode that day paged nothing and was caught by eye); a new
critical-events-only Telegram chat, because the monitoring channel is cluttered; and the
"Options feed down" CRITICAL investigated - which feed, why, and the message should say which.
Alert delivery itself was confirmed working by the operator ("the critical alerts came
through so no bug there").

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

### 2.3 Option-subscription scope (the Q2 record)

Measured on the wire 2026-08-31: 2,669 distinct quoting GC option symbols across 11 expiration
roots, ~73% of all feed messages, while Python tracks 1,280 strikes (the ±$200 band).
`subscribe_options_underlying` is a template-105 chain subscribe per root+expiry with NO strike
filter, so roughly 1,400 streamed strikes are paid for and discarded on arrival. Subscribing by
strike range would cut about half the options load with zero analytics loss (the analysts and
GEX consume the monthly and week-1 quotes inside the band; UOA reads trades, unaffected).
Bridge-side change, operator decision, NOT part of this plan.

## 3. The WARNING calibration (locked)

Eight days of `bridge.feed_age_seconds` samples (values < 50000): 45-60s: 93; 60-90s: 157;
90-180s: 209; >180s: 4,165. Worst measured self-recovering spike: 83.6s (so amplitude alone
cannot separate a real episode from a transient; the 120s sustain is what does). The unpaged
2026-08-31 episode held ~81s for ~25 minutes. Hence: floor 60 (exclusive, below the spike),
sustain 120, ceiling 180 (above the line the CRITICAL owns the page; one episode, one page).

## 4. The red state (committed, `a4663b2e`)

19 failing tests, each red for its stated missing behaviour:

- `tests/integration/test_monitoring_feed_age_warning.py` (new) - the tier itself, the unpaged
  episode, no-false-fire, and the two-rules-one-key coexistence (per-rule sustain clock and
  cooldown). Its module docstring carries the collision hazard.
- `tests/test_monitoring.py` - the options alert carries the reason; the alert header names
  the active product; `_deliver_alert` passes `severity` to the bot.
- `tests/test_telegram_formatters.py` - `format_monitoring_alert(..., instrument="GC")`
  renders `<b>GC MONITORING ALERT - CRITICAL</b>`.
- `tests/test_telegram_bot.py` - CRITICAL routes to `monitoring_critical_chat_id` with no
  `message_thread_id`; WARNING stays in the monitoring thread; no chat configured falls back
  to the monitoring thread.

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

(After the D-row is allocated in §8, replace the section pointer in that comment with the
Dnnn.)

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

- Ctor (:51): new param `monitoring_critical_chat_id: str | None = None`, stored.
- `_send_to_topic` (:303-388): keyword-only `chat_id: str | None = None`;
  `target_chat = chat_id or self.group_id`, used at the suppression guard (:333), the
  `send_message` kwargs (:349), and the rate-limiter acquire (:358). The existing
  `thread_id != 1` gate is what keeps a chat send free of `message_thread_id`.
- `broadcast_monitoring` (:677-678) becomes:

```python
async def broadcast_monitoring(self, text: str, *, severity: str | None = None) -> None:
    if severity == "CRITICAL" and self.monitoring_critical_chat_id:
        await self._send_to_topic(1, text, chat_id=self.monitoring_critical_chat_id)
        return
    await self._send_to_topic(self.monitoring_thread_id, text)
```

Heartbeats call it with no severity and stay in the monitoring thread by construction.

### 5.4 `src/booksmart/main.py`

The `BookSmartBot(...)` construction (anchor `group_id=instance.delivery.chat_id`,
~:3394-3426): add `monitoring_critical_chat_id=instance.delivery.monitoring_chat_id,`.

### 5.5 `src/booksmart/products/profiles.py`

`DeliveryConfig` (:91-104): update the docstring only - `monitoring_chat_id` is now the
critical-events chat consumed by the bot, no longer "parsed for forward-compat". The parse in
`_parse_delivery` already exists; no profile YAML sets the key yet, so the fallback path is
what ships live until the operator provides the chat id.

## 6. Gates

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expect the 19 reds to go green and nothing else to move. The editable install points at the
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
8. The instrument tag removed (kills the formatter and header tests).
9. The chat fallback removed, i.e. critical with no chat sends nowhere (kills
   `test_broadcast_monitoring_critical_falls_back_without_a_chat`).

## 8. Close

1. Allocate the next two `Dnnn` in `docs/work-inventory.md` (grep the highest `**Dnnn**`;
   D483 as of 2026-08-31; commit the append path-scoped immediately). Row A: the WARNING tier
   plus per-rule alert state (§3 calibration, the 83.6s spike, the unpaged 81s episode).
   Row B: the critical-chat routing semantics (CRITICALs to `monitoring_chat_id`, mandatory
   fallback, heartbeats and WARNINGs stay put). Both recorded per D298 as *operator went with
   a decision I recommended*.
2. Update this STATUS block as work lands (every state-changing step, not at the end), commit
   with the step.
3. Write `tasks/monitoring-criticals-impl-report.md` (gates output, mutation tally, anything
   found off-plan) and push.

## 9. Activation (operator + peer session; nothing here is the implementer's)

- Code half: image rebuild + recreate, off-RTH; deploys ship from the peer session (D480).
  Before any recreate, the `.env.prod` staged-deploy check (D340/D305).
- Chat half: operator creates the critical-events group chat, adds the three bots, provides
  the id; then `delivery.monitoring_chat_id: "<id>"` in
  `config/profiles/{gc,es-draft,nq-draft}.yaml`. That directory is a LIVE BIND MOUNT: the
  edit is inside the running containers instantly, read once and cached, so it takes effect
  per-process on the next start. Until both halves land, CRITICALs keep flowing to the
  monitoring thread (the fallback).
- A classifier refusal on any of this is a retryable event; count attempts, report the count,
  build no theory.
