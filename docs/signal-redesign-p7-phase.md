# P7 phase gate - signal redesign live emission

```
STATUS: complete
LAST UPDATED: report complete and on disk. All six dispatch questions answered below, eight findings
  confirmed (0 blocker, 4 major, 4 minor), four candidates refuted with reasons, verdict written.
  Last check before the flip: ledger.py:470-483 confirms EXPIRED files nothing, which is what makes
  P7-3's trigger-is-not-the-confirming-episode case real rather than theoretical.
CHECKED (clean unless a finding says otherwise): the emission call chain end to end -
  runner._record -> _feed_ledger -> ledger.emission_check -> runner._arm -> EpisodeArmed ->
  EpisodeEmissionService.on_armed -> EpisodeEmitter.build -> to_signal -> save_signal ->
  bot.broadcast_signal -> format_signal -> _send_to_topic. Also read: ledger.py whole,
  runner.py:640-719, episode_emission.py whole, templates.py EpisodesTemplate + _section,
  config.py load_episodes_config, main.py:2200-2246 / 2500-2531 / 3416-3430,
  repository.py save_signal + count_signals_for_session, core/booksmart_data.py:83-197,
  core/models.py:268-302 (pattern_episodes), signal_code.py whole, formatters.py:505-605,
  telegram/bot.py broadcast_signal + _send_to_topic, event_bus.py:60-98, all four named test files,
  and the plan at 4505-4530, 4925-5105, 5138-5240, 5242-5520, 5812-5840, 6378-6570.
CONFIRMED: P7-1 restart refills the budget and duplicates the code (major).
  P7-2 save_signal fail-open delivers with no row and logs a save that did not happen (major).
  P7-3 the persisted row cannot be joined to its confirming episode without parsing prose (major).
  P7-4 the plan claims a kill switch that does not need a restart; the code needs one (major).
  P7-5 runbook step 10 verifies the file, not the running process (minor).
  P7-6 a failed save spends a budget slot (minor).
  P7-7 log_enabled=false silently disarms emission (minor).
  P7-8 the header drops the tier and omits the episode type, against plan:6409-6414 (minor).
OUTSTANDING: nothing investigable with the tools available. Every mechanical gate (pytest, ruff,
  mutations, red-before-green history) is unrunnable in this session - see the limitation section,
  which is itself part of the verdict.
```

Reviewed commit as briefed: `fccee6d9aa1d172d343192a34d203026adf674f4`.

---

## VERDICT: REJECT (fix-first), and escalate the arming decision to the operator

REJECT is not a claim that the code is dangerous tonight. It is two things:

1. **Four major findings, three of which are one-line or few-line fixes**, and one of which (P7-3)
   defeats the property P7.2 was declared load-bearing for. None of them needs a redesign.
2. ⛔ **The mechanical gates that this phase's own standard requires were not run by this review
   and could not be.** The Bash tool is dead in this session, so `python -m pytest tests -q`,
   `python -m ruff check --no-cache`, every `pin-the-defect` mutation and the entire red-before-green
   commit history are unverified. Per this repo's own rule that a mechanical gate outranks a
   reviewer's reasoning, **an approval from a reviewer that ran no gate is not worth what it looks
   like**, and this is the last review in front of a message that reaches a human phone under a
   no-shadow-launch ruling. The plan's own §5 says exactly this: "From P7 onward the system is live
   to a human's phone."

**This is the live emission path and it is irreversible in the one direction that matters** (a
message on a phone cannot be recalled, plan:6556). Per the escalation rule, this belongs at
`opus-reviewer` on `max` before the 21:00Z window, or at minimum a re-run of this same review in a
session with a working shell so the suite, ruff and the mutations are actually executed.

**What REJECT does not mean.** Arming at 0.60 tonight is very likely to emit nothing at all
(plan:6426-6431: 292 evaluations, `conviction_met` true zero times, conviction max 0.467). So the
realistic blast radius of every finding below is close to zero for the first session, and I have
weighted severity accordingly - nothing is graded blocker. **But that same fact cuts the other way
and is worth saying plainly: a zero-emission session exercises none of P7-1, P7-2, P7-3 or P7-6,
so the session that is supposed to falsify the delivery path will not touch the four defects in
it.** Step 12's "watch one full session" is not a check that finds these.

---

## Cull

**Ten raw candidates -> eight confirmed -> four refuted** (two candidates split into a confirmed
half and a refuted half, which is why the numbers do not sum). Refutations are at the bottom with
their reasons; none has been deleted.

---

## Tooling limitation, because it bounds everything below

**The Bash tool is non-functional in this session.** Every invocation returns empty output,
including a bare `echo hello`, `ls`, `pwd`, `git rev-parse --short HEAD`, and the same with the
sandbox disabled. A command redirecting into the scratchpad produced no file. Retried at the start
of this pass; still dead. So in this run I **cannot**:

- resolve `git show fccee6d9:<path>`, so citations below are against the **working copy**, not the
  reviewed sha;
- read the implementing diffs (`c3ebb0bd` ... `324af324`) as diffs;
- check the red-before-green commit pairing, which is a git-history question by construction;
- run `python -m pytest tests -q` or `python -m ruff check --no-cache src scripts tests`;
- run any mutation, so no finding below is backed by a killed mutant and no claim about which test
  a change would fail has been executed.

Per AGENTS.md I anchored on identifiers rather than numbers. **Line numbers below are working-copy
numbers at review time and a peer session is committing to this tree**, so re-resolve any citation
that does not land.

---

## Findings

### Blocker

**None.** Stated explicitly rather than omitted. Nothing found can emit with the breaker off,
nothing found can send a message the gate did not arm, and nothing found corrupts the episode log.

### Major

---

#### P7-1 [major] `src/booksmart/signals/episode_emission.py:106-107`, `:127-141` - a process restart refills the emission budget and re-issues signal codes that are already in use

`EpisodeEmitter` holds the budget in memory:

```python
self._session = ""
self._count = 0
```

`build` resets `_count` on a killzone change and otherwise increments it. Nothing is read from or
written to the store. **The answer to dispatch question 2's "can the cap be bypassed by a restart?"
is yes, without qualification.** A restart inside a killzone resets `_count` to 0 and the product
gets a fresh `max_emissions_per_session` for the remainder of that killzone. Repeated restarts
remove the cap entirely.

**Why this is not theoretical here.** `scripts/docker_autoheal.ps1` runs from a Windows Scheduled
Task every five minutes and restarts containers unattended (AGENTS.md). The cap's stated purpose is
"a misfiring detector costs the trader a handful of messages rather than a flooded phone"
(plan:6550-6552) - and a misfiring detector is precisely the condition that correlates with an
unhealthy container and an autoheal restart. The safety mechanism is weakest in the scenario it
exists for.

**Second harm, independent of the budget.** `_count` is also the sequence in the signal code
(`:146-149`, `"EP" + build_signal_code(source_date_for(decision.at), session_abbrev(session), self._count)`).
After a restart in the same killzone the next emission is issued `EP<DDMMYY><SESS>1` again, which is
already the code of an earlier row. `signal_code` is indexed and **not** unique
(`signals/repository.py:76-79`), so both rows persist under one identifier and any later read keyed
on the code (`get_signal_by_code`, `update_signal_payload`, `signals/outcomes.py:104`'s
`SignalEventModel.signal_id == BdSignalModel.signal_code` join) matches both.

**Why it is wrong rather than merely different.** The restart-safe pattern already exists in the
same package and its docstring names this exact hazard.
`src/booksmart/signals/repository.py:196-211`:

> `prefix` is the `DDMMYY`+session string; the running per-session sequence is this count + 1.
> **Counting persisted rows is what keeps a restart from resetting it.**

The AI orchestrator uses it (`ai/orchestrator.py:1678-1684`). The episode path re-implemented the
counter in memory instead, so it diverges from the convention in the module it imports
`build_signal_code` from.

**Suggested fix.** Derive both the sequence and the cap check from the store, reusing the existing
function with the `EP` prefix included:

```python
prefix = f"EP{source_date_for(decision.at):%d%m%y}{session_abbrev(session)}"
seq = await count_signals_for_session(prefix, self.instrument) + 1
if seq > self.max_per_session: ... return None
```

That makes `build` async, which `on_armed` already is. Note `count_signals_for_session` returns 0
when the store is not ready, which fails open in the same direction as P7-2 and should be handled
with it. If a store round-trip on this path is unwanted, the cheaper alternative is to keep the
in-memory counter and seed it once per killzone from the same count.

**Test that should pin it:** none exists. `tests/signals/test_episode_emission.py` builds a fresh
`EpisodeEmissionService` per test, so a restart is indistinguishable from a first boot in the whole
suite. The red test is: publish `max_per_session` events, construct a **new** service with the same
store, publish one more, assert no fourth row and no fourth send.

---

#### P7-2 [major] `src/booksmart/signals/episode_emission.py:200-213` - `save_signal`'s return is discarded, so a degraded store delivers to Telegram with no row and logs a save that did not happen

```python
await save_signal(payload)
logger.info("episodes.emission_saved", ...)
if self._deliver is None:
    return
await self._deliver(payload)
```

`save_signal` (`signals/repository.py:49-51`) is:

```python
if not bd_ready():
    bd_degraded("save_signal")
    return 0
```

`bd_ready()` is `_bd_session_factory is not None` (`core/booksmart_data.py:165-167`), set only by
`init_booksmart_data`. `main.py:2225-2231` wraps that call in `try/except Exception` and **continues
booting on failure** with a warning. So a process that failed to construct the store engine runs
normally, and every episode emission it produces is sent to the trader's phone with **no row
written**, while `episodes.emission_saved` is logged as though one was.

**Why this defeats the stated property.** `on_armed`'s own docstring (`:186-189`) says "Persisting
is the load-bearing half: an emission nobody scores teaches P8 nothing, **so the store comes before
anything a trader sees**". Ordering is not the property that matters here - a store call that
silently no-ops is ordered correctly and buys nothing. Under the no-shadow-launch ruling the row is
the only record that the emission happened at all, so this is the one failure mode where the
delivery survives and the evidence does not.

**The false log line is the sharper half.** `episodes.emission_saved` is what an operator or a later
session greps to confirm the path worked. It is written unconditionally. The `bd_degraded` warning
that would contradict it is logged **once per function per process** (`booksmart_data.py:181-187`),
so emissions 2..n carry no counter-evidence anywhere in the log.

**Bounding it honestly.** The commoner outage - Postgres unreachable while the engine object exists
- is **fail-safe** and I verified it: SQLAlchemy engines are lazy, so `bd_ready()` stays true,
`get_bd_session` raises on connect, the exception propagates out of `on_armed`, and
`EventBus.publish` catches and logs it (`event_bus.py:82-86`) before any send. So the exposure is
narrow: it needs `create_async_engine` itself to have raised at boot (a malformed `DATABASE_URL`, a
missing driver). Narrow, silent, and on the irreversible side of the system.

**Suggested fix.** One line plus a guard:

```python
row_id = await save_signal(payload)
if not row_id:
    logger.error("episodes.emission_not_persisted", instrument=..., code=...)
    return
```

Returning rather than sending is what the docstring's own reasoning implies; at absolute minimum,
do not log `emission_saved` when nothing was saved.

**Test that should pin it:** none exists. Every DB arm in `tests/signals/test_episode_emission.py`
runs under the `bd_session` fixture, so `bd_ready()` is true in all 13 tests and the degraded arm is
never executed. The red test is: publish an `EpisodeArmed` with the store uninitialised, assert the
deliver spy was not called. **A mutation that deletes the `await save_signal(payload)` line entirely
would still pass the current suite's delivery arms** - only the row-count arms would catch it, and
they run with a healthy store.

---

#### P7-3 [major] `src/booksmart/signals/episode_emission.py:68-88` - the persisted row cannot be joined back to its confirming episode except by parsing prose, which the plan names as a defect

This is dispatch question 5, and it is the one I would not ship.

`to_signal()` persists: `id`, `instrument`, `signal_type`, `confidence`, `timestamp`, `trigger`,
`episode_emission`, `episode_type`, `level_price`, `conviction`, `conviction_threshold`,
`bias_reasoning`.

The plan states, as an operator-ruled correction to its own first revision (plan:6394-6397):

> ⚠️ **The marker is NOT what lets P8 separate the two populations** ... Every emission persists
> through `save_signal` **carrying its episode id**, so the scorer separates them in the database and
> never parses message text. **Text parsing as a data path would be a defect.**

Separating the two *populations* is satisfied - `episode_emission: True` does that. **Carrying the
episode id is not.** There is no episode id in the payload, and there is none available to put
there: `EpisodeEvent` (`episodes/events.py:39-74`) has no surrogate id, `EvidenceContribution`
(`ledger.py:171-186`) has none, and the only id is `pattern_episodes.id`, a `BigInteger` autoincrement
(`core/models.py:280`) that exists only after the batch writer inserts.

**The natural-key join is broken too, and this is the part a reader will miss.** The payload mixes
two different episodes' identities:

- `episode_type` and `level_price` come from the **confirming** contribution (`fresh`, `:150-154`).
- `timestamp` is `decision.at`, which is the **triggering** episode's `resolved_at`
  (`runner.py:668-669` passes `event.resolved_at`).

P7.1's own DONE note says the two are not always the same episode (plan:4927-4931), and the case
where they diverge is concrete and confirmed at `ledger.py:470-483`: an EXPIRED trigger returns
`None` from `_signed_weight` and so files no contribution, while the gate still runs, which makes the
confirmation an **older** episode. A P8 join on `(instrument, episode_type, level_price, timestamp)`
then matches **no** `pattern_episodes` row, because that combination never existed as one. The
failure is silent - a missing join, not an error.

The only surviving link is `confirming_age_s`, which appears **nowhere as a field**. It exists only
inside the `bias_reasoning` prose, formatted `{self.confirming_age_s:.0f}s old` (`:60`) - rounded to
a whole second, embedded in a sentence, in the exact "text parsing as a data path" shape the plan
forbids by name.

**The codebase already recognised this problem one layer up and solved it.** The shadow-log line at
`runner.py:689-692` carries this comment:

> The exchange stamp the decision was computed at, not the wall clock ... **A line carries no episode
> id, so this is what joins it back to its row.**

The shadow log carries `at` deliberately as its join key. The emission payload, which is the
*durable* half and the one P8 actually reads, does not carry the equivalent.

**Suggested fix.** One field, and the value is already in scope in `build`:

```python
"confirming_at": fresh.at.isoformat(),   # == pattern_episodes.resolved_at
```

`EvidenceContribution.at` is filed from `event.resolved_at` (`ledger.py:301-310`), so
`(instrument, episode_type, side, level_price, confirming_at)` is an exact join into
`pattern_episodes`. Add `"side": fresh.side` too if the confirming side is ever allowed to differ
from `signal_type`. Alternatively give `EpisodeEvent` a surrogate id at construction and carry it
through - larger, and it also fixes the shadow log, but it is a P8-scope change and the one-line
version is enough to unblock the join.

**Test that should pin it:** none exists. No test in `tests/signals/test_episode_emission.py`
asserts a join back to `pattern_episodes` at all; the payload arms assert key presence and values,
which is a restatement of `to_signal` rather than of the requirement. The red test is: log an
EXPIRED trigger and an older PROMOTED confirmation, arm, then resolve the persisted row to exactly
one `pattern_episodes` row using structured fields only.

---

#### P7-4 [major] `tasks/signal-redesign-implementation-plan-2026-08-22.md:6545-6549` and `:4520-4522` versus `src/booksmart/main.py:2507-2519` - the plan promises a kill switch that takes effect without a restart; the shipped one needs a restart

The code is defensible. The record is not, and the record is what the operator reads during an
incident.

**What the code does.** `main.py:2507-2509` builds `LedgerConfig` once, from
`load_episodes_config(analysis_template)`, and it is a frozen dataclass. `:2519` passes
`emission_enabled=lambda: bias_ledger.config.emission_enabled`. The callable is genuinely invoked per
evaluation (`runner.py:669`) - and it re-reads a **boot-time snapshot** every time. Editing
`config/templates/gc-default.yaml` reaches the running process not at all. The code comment at
`:2517-2518` says so accurately: "arming is a restart rather than a recreate."

**What the plan says in three places, two of which are wrong about the shipped system:**

| plan location | claim | true of the shipped code? |
|---|---|---|
| `:4520-4522` (P4 requirement) | "The flag is the kill switch, so it must be read per evaluation and not captured at construction. A flag latched at startup cannot stop anything without a restart, **which is the opposite of what a kill switch is for**." | **No.** The flag is latched at startup. The per-evaluation read reads the latch. |
| `:6545-6549` (the operational bar) | "flipping it off **reaches every new evaluation the moment the edit returns**" | **No.** It reaches nothing until a restart. |
| `:5224-5231` (P7.4a) | the `config/` home moves arming from a recreate to a restart "**and no further**"; a zero-restart switch is "deliberately **not** done" | **Yes.** This is the accurate one. |

So P7.4a quietly re-decided a requirement that §2.1 had stated with a ⚠️, which is exactly the
"decision quietly re-made" shape this review is asked to catch. **The re-decision itself is
reasonable** - a filesystem read on the evaluation path is a real cost, and DE-24 already owns the
`runtime_triggers` no-restart tier. What is not acceptable is that the paragraph titled *"The
operational bar, which is what the raised pre-launch bar actually buys"* still asserts the property
that was given up, and it sits four lines above *"A message on a phone cannot be recalled."* An
operator who needs to stop emissions mid-session will edit the YAML, watch it take effect on
nothing, and lose the time it takes to work out why.

**Suggested fix (documentation and runbook, not code).**

1. Correct `:6545-6549` and `:4520-4522` to match `:5224-5231`.
2. Give the runbook an explicit abort step, since it currently has none. The real abort ladder is:
   **immediate** - `docker compose --env-file .env.prod -p booksmart stop booksmart` (stops the
   product, emissions included, instantly); **clean** - edit `emission_enabled: false` in
   `config/templates/gc-default.yaml`, then `docker compose ... restart booksmart`, and note that
   the edit alone does nothing until the restart.
3. This is text a human reads, so the wording is the operator's; the factual correction is not.

---

### Minor

---

#### P7-5 [minor] `tasks/signal-redesign-implementation-plan-2026-08-22.md:5488-5492` - step 10 verifies the file, not the running process, and a free direct instrument already exists

Step 10 arms GC with `restart`, then confirms with:

```powershell
docker compose ... exec -T booksmart python -c "... print(load_episodes_config(load_template('/app/config/templates/gc-default.yaml')).emission_enabled)"
```

That is a **new** Python process reading the file. It prints `True` whenever the file says `true` -
including when the `restart` did not take, was issued against the wrong service or project, or the
container came back on a stale process. It cannot distinguish "armed" from "the file is right and
nothing read it". Given P7-4, that is precisely the distinction step 10 exists to make.

**The direct measurement already exists and costs nothing.** `BiasLedger.__init__` logs
`logger.info("episodes.ledger_priors", instrument=..., **asdict(self.config))` (`ledger.py:292-294`),
and `emission_enabled` is a `LedgerConfig` field (`:85`), so the running process announces its own
effective flag at construction:

```powershell
docker compose --env-file .env.prod -p booksmart logs --tail 200 booksmart | Select-String ledger_priors
```

A line stamped after the restart with `emission_enabled=True` is the actual state of the actual
process. **Keep the existing check as well** - it confirms the file parses - but the log line is
what closes the step. This also satisfies the plan's own instruction at `:6548-6549` to "verify it
from inside the container rather than from the repo" in the sense that was meant.

The failure direction is safe (the operator believes GC is armed when it is not, so nothing is
sent), which is why this is minor rather than major.

---

#### P7-6 [minor] `src/booksmart/signals/episode_emission.py:141` and `:200` - a failed persist spends a budget slot

`build` increments `_count` and returns; `save_signal` then raises (the Postgres-unreachable path,
which I confirmed is the fail-safe one under P7-2). The exception leaves `on_armed`, `EventBus.publish`
catches it, and no message is sent - correct - **but the slot is gone**. With `max_emissions_per_session`
at 3, three failed persists inside one killzone exhaust the product's budget for that killzone, and a
recovery within the same window emits nothing. The subsequent `episodes.emission_budget_spent`
warnings then describe a cap that was never actually spent on a trader-visible emission, which
misreads afterwards as a busy session.

The budget counts **attempts**, not deliveries. Given the cap is the flood control, counting attempts
is arguably the conservative choice - but it is undocumented and unstated, and it interacts with
P7-1 in opposite directions (a restart refills what a failed save consumed). Worth one decision
rather than being left as an accident.

**Suggested fix:** either increment after a successful persist, or state in the docstring that the
budget bounds attempts. The store-derived counter proposed for P7-1 resolves this for free, since a
failed insert leaves no row to count.

---

#### P7-7 [minor] `src/booksmart/main.py:2524-2531` - `log_enabled: false` silently disarms emission, and the warning does not say so

`EpisodeRunner.subscribe` is what sets `self._event_bus`, and it is called only when
`bias_ledger.config.log_enabled` is true. With `log_enabled: false`:

- no episodes reach the ledger, so nothing can arm;
- `_arm`'s `self._event_bus is None` limb would refuse anyway (`runner.py:714`).

So `emission_enabled: true` is inert while `log_enabled: false`, and the warning logged at
`:2527-2531` names only the log consequence ("the episode log is subscribed to nothing and will
record no rows for this product"). An operator who quiets the episode log during an incident
disarms the emission gate without being told, and re-arming later by flipping `emission_enabled`
will appear to do nothing.

The direction is safe - the coupling can only disarm, never arm - which is why this is minor.
`log_enabled` defaults `True` (`ledger.py:86`) and P7.4b writes only `emission_enabled`, so it does
not fire tonight.

**Suggested fix:** extend the warning to name the emission consequence, or refuse the combination at
`__post_init__` the way `LedgerConfig` already refuses a zero budget (D439's flag would then be
honest about what it gates).

---

#### P7-8 [minor] `src/booksmart/telegram/formatters.py:548-549` - the header drops the confidence tier and carries no episode type, against plan:6409-6414, and the P7.3 wording flag does not mention it

Dispatch question 6. **The wording is the operator's call and I am not treating it as a defect to
fix** - what I am reporting is that a plan paragraph was decided against without being flagged.

The plan's recommendation (`:6409-6414`):

> Keep the existing tier prefix, because confidence still matters, and **add the mechanism beside it
> rather than in place of it**. The episode type is the informative part and **belongs in the
> header**, because a Telegram thread list previews the header alone ... So `STOP RUN RECLAIM - LOW
> SIGNAL 412 - LONG GC` rather than a generic `EPISODE SIGNAL`, **which is internal vocabulary that
> names the plumbing instead of what happened.**

The shipped code:

```python
elif is_episode:
    prefix = "EPISODE"
```

is an `elif` in front of `"LOW SIGNAL" if is_low else "SIGNAL"`, so the tier is replaced, not joined.
The rendered header is `EPISODE EP250826NY1 - LONG GCZ6`: no tier, and `STOP_RUN_RECLAIM` appears
only inside the Reasoning block, which is invisible in a thread preview - the exact loss the plan's
paragraph was written to prevent. The plan's second listed alternative was "a bare `EPISODE` prefix
**composed onto the tier**", which this is not either.

P7.3's DONE block flags three wording choices to the operator (`:5056-5074`) and this is not among
them: item 1 covers `EPISODE` versus `BIAS`, item 2 covers `Conviction` replacing `Confidence` **in
the body field**. Dropping the tier from the **header** and omitting the episode type went
unrecorded.

Two smaller observations on the same message, offered as observations only:

- **`Conviction: 0.60` is uninterpretable in a preview.** The scale and the threshold are not on that
  line; the threshold is recoverable from the Reasoning block ("Conviction 0.60 against a 0.60
  threshold"), which a reader must open the message to see. `Conviction: 0.60 / 0.60` or similar
  would carry it.
- **`Level: $3,408.00` does not say what the level is.** It is the confirming episode's level, sitting
  two lines above a rider saying no entry, stop or target is computed. A reader can take it as a price
  to act at. "Episode level" would remove the ambiguity.

Nothing in the message is **factually wrong**: the rider's claims are all true of the payload (no
entry, stop or target is present; there is no live track record), the conviction and threshold are
the values the gate used, and the level is the confirming episode's own.

**Suggested fix:** none in code until the operator rules. Add the dropped-tier and missing-episode-type
choice to P7.3's flagged list so it is decided rather than inherited.

---

## Dispatch questions, answered directly

**Q1 - Can this emit when it should not? CLEAN.** Exhaustive: `EpisodeArmed` has exactly one publisher
(`runner.py:716-718`) and exactly one subscriber (`episode_emission.py:183`), confirmed by grep across
`src/`. `_arm` returns early unless `decision.emit`, and `emit = enabled and conviction_met and fresh
is not None` (`ledger.py:389`), so the breaker is folded in and cannot be bypassed by moving either
other limb. `EpisodeEmitter.build` **raises** on an unarmed decision rather than building one
(`:125-126`). `enabled` is a per-call keyword argument and is never stored on the ledger
(`ledger.py:367`, docstring `:376-379`). Two further paths I checked and found safe: `_record` is
gated on `runtime_flags.SEEDING_ACTIVE`, so the seeder's replay never feeds the ledger; and
`drain()`/`reset()` resolve in-flight candidates as INVALIDATED, which files a negative and so blocks
`_fresh_confirmation` (`ledger.py:399-428`) - a shutdown or a roll cannot arm on its way out.
**`conviction_threshold` is `0.60` at `ledger.py:58` and nothing rescales it**: `conviction` is
`min(1.0, max(0.0, raw))` and is compared to `self.config.conviction_threshold` directly. The only
qualification is P7-4: "read at each evaluation" is true of the call and false of the value.

**Q2 - The budget.** "Session" means **killzone** (`_SCHEDULER.get_current_session`, one of
SYDNEY/ASIA/LONDON/NEW_YORK), so it resets four times a day and not on the 21:00Z CME boundary. **That
is intended and is stated in the plan** (`:5822-5830`, including the "~12 per product per day, not
three, and saying so is the point" line), so it is not a finding - see the refuted list. The
**off-by-one is correct**: `if self._count >= self.max_per_session: return None` before the increment
admits exactly `max_per_session` emissions per killzone. The **restart bypass is real: P7-1.**

**Q3 - `_SANCTIONED_PUBLISH`. CLEAN.** `tests/episodes/test_episode_runner.py` asserts
`sorted(set(hits)) == sorted(_SANCTIONED_PUBLISH)` - **equality**, so the guard fails in both
directions and a third publisher appearing fails it. The two entries are `("runner.py", "_broadcast",
"publish_sync")` and `("runner.py", "_arm", "publish_sync")`. `_PUBLISHING_METHODS` is derived from
`dir(EventBus)` rather than hardcoded, so a new bus method is covered automatically. The import guard
(`_FORBIDDEN_PARTS = {"telegram", "formatters", "bot", "signals", "ai"}`) still holds: `episodes/`
names no delivery type, and `EpisodeArmed` lives in `ledger.py` with a docstring saying why. The
direction is right - `signals/episode_emission.py` imports `episodes.ledger`, never the reverse.

**Q4 - The template field. CLEAN.** `EpisodesTemplate` (`products/templates.py:232-256`) declares
every field `| None = None`, `_section` (`:293`) raises `TemplateError` on an unknown key inside a
known section, and `load_episodes_config` skips `None` so an absent field falls to the dataclass
default. `emission_enabled` defaults **`False`** (`ledger.py:85`) and `__post_init__` refuses a
non-bool, so a quoted `"false"` in YAML is rejected rather than being read as truthy. A GC-only
`episodes:` block leaves ES and NQ on defaults, which is disarmed - and the runbook's step 11 says so.
The exact shape `episodes:\n  emission_enabled: true\n` is pinned by a test in
`tests/episodes/test_ledger_config.py`. The live-mount ordering hazard is handled properly: **runbook
step 8 reproduced `TemplateError: unknown key(s) ['emission_enabled'] in template section 'episodes'`
against the currently deployed image with `parse_rc=1`**, which is a proven negative control taken
before the mount is touched, and the block is appended only after the new image is running.

**Q5 - Persistence. NOT CLEAN: P7-3.** The row carries enough to separate the populations and not
enough to join one to its episode.

**Q6 - The message text. Nothing factually wrong; two ambiguities and one plan divergence: P7-8.**

---

## Refuted candidates (kept, not deleted)

1. **"The budget is per killzone, so the effective cap is 4x DE-15's number - 12/day, not 3/day."**
   **REFUTED as a defect** by `plan:5822-5830`, which states the killzone semantics and the "about 12
   per product, not three, and saying so is the point" worst case explicitly, with reasoning. It is a
   recorded decision, not drift. Survives only as context for Q2.
2. **"The breaker is a boot snapshot, so the kill switch is broken."** **REFUTED as a code defect** by
   `plan:5224-5231` ("What 4a does NOT buy"), which decides the restart cost deliberately and declines
   the zero-restart switch with a reason, and by runbook step 10 using `restart`. The code comment at
   `main.py:2517-2518` matches. What survived is only the **record** half: two other plan passages
   still promise the property that was given up - that is P7-4.
3. **"The episode formatter tests are vacuous - the assertions contain a `\b` backspace escape that
   can never match `</b>`."** **REFUTED**: a Grep display artifact. `Read` of
   `tests/test_telegram_formatters.py:257-299` shows the file contains `</b>`. Refuted before it was
   ever reported.
4. **"`runner._arm` references `runtime_triggers` and reaches a no-restart path."** **REFUTED**: no
   such reference exists; I had conflated DE-24's *proposed* no-restart tier (plan:5229-5231, not
   built) with the shipped code.

---

## What I verified, and what I could not

**Verified by reading, at source level:** every claim in the Q1-Q6 answers above, each traced to the
file and line cited. The publisher/subscriber exhaustiveness for `EpisodeArmed` was established by
grep across `src/` rather than by inspection of the call chain alone.

**Could NOT verify, all for the same reason (the Bash tool returns empty output for every command,
retried twice this session):**

- `python -m pytest tests -q` - **not run.** No claim below about a test passing is executed; the four
  named test files were read, not run.
- `python -m ruff check --no-cache src scripts tests` - **not run.** Note this repo's own warning that
  the cached form reports false clean, so even a prior "ruff clean" in the plan needs the `--no-cache`
  form to count.
- **Every `pin-the-defect` mutation - not run.** Where I say "a mutation deleting X would survive"
  (P7-2), that is reasoning from the fixture setup, not a killed or surviving mutant. Treat it as a
  hypothesis to execute, not a result.
- **The red-before-green commit pairing across `c3ebb0bd` ... `324af324` - not checked at all.** It is
  a git-history question and git is unreachable. The plan's own DONE block claims the pairing per step
  (`:4925-4926`, `:4956-4957`, `:4975-4976`, `:5022-5025`) and records one honest failure
  (`f01eb4c2` shipped red against the import guard, fixed at `428ee390`), which is a good sign about
  the process but is the implementer's own account and is exactly what an independent check exists to
  confirm.
- **Citations are against the working copy, not `fccee6d9`.** A peer session is committing to this
  tree; re-resolve any line that does not land.
- **Nothing was checked against the running containers.** No `docker inspect`, no log read, no
  `episodes.ledger_priors` line. The P7-5 recommendation is derived from the code that writes that
  log, not from an observed line.
```
