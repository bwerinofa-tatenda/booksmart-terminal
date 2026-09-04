# COB WP1 / WP2 implementation review (C1, C5, C6)

```
STATUS: complete
LAST UPDATED: all mutation work done and reverted byte-exactly; DE-57 counter-probe
              re-run on clean code AND under MUT-L with fresh output; verdict, cull,
              findings, refuted list and "what I verified" all written below
TOOLS: Bash WORKS (side-effect probe: wrote scratchpad/bashprobe.txt via Bash,
       confirmed present via PowerShell Test-Path -> True). PowerShell WORKS
       (python 3.12.10). Both gates (pytest, ruff) are runnable, so mechanical
       evidence is available and every claim below is labelled VERIFIED or ANALYTIC.
       The `Edit` tool is DISABLED this session, so mutate-and-revert went through
       a byte-exact backup/apply/restore helper in the scratchpad rather than
       `Edit` or `sed -i` (the repo is pure CRLF: measured crlf=869 lf=869 on
       dynamics.py, and `sed -i` rewrites line endings and exits 0 on no match).
CHECKED: the five diffs (b5f96315, 0aaf011f, f232a39b, 6643acc2, f108459a);
         indicators/liquidity/heatmap.py on_book_update, _refresh_key_levels,
         reset_session, reset_daily, _recent_removed_* ; indicators/liquidity/
         dynamics.py on_frame, _detect_regime, _reset_regime_state, reset_session,
         get_summary, _dwell_seconds; feeds/nats_feed.py _handle_bridge_restart,
         _announce_feed_gap, _on_reconnected, _on_status_message,
         wait_for_bridge_ready; feeds/simulator/replay_feed.py in full;
         main.py on_feed_reconnected, reset_market_runtime_state, the REPLAY
         construction at :2300; monitoring/service.py record_feed_reconnect,
         notify_indicator_reset, _safe_alert; options/feeds/nats_options_feed.py
         resubscribe_after_bridge_restart; core/event_bus.py; both new test files;
         scripts/replay_session.py; every ReplayFeed construction in the repo;
         every FeedReconnected reference in src/; docs/work-inventory.md DE-57;
         docs/cob-predeploy-council.md C1/C5/C6 rows.
         CLEAN: the prefactor f232a39b is genuinely behaviour-preserving (lifted
         block byte-identical, same position in reset_session, no test file
         touched). C1 is complete at ALL THREE consumers. C5's "do not change
         < to <=" was respected (dynamics.py:169 is still `<`). BaseFeed was not
         modified. Full suite, ruff and test_hygiene are all green at HEAD.
CONFIRMED: 1 major, 3 minor. 11 hypotheses refuted. Details below.
OUTSTANDING: nothing - the report below is complete; STATUS flips last.
```

Subject: the implementation of C1 (frame clock), C5 (replay rewind guard) and C6
(`FeedReconnected` publishers) across five commits, against the D505 adjudication.

HEAD under review: `f108459a`. Line citations are against that revision.

> Note on drift: while this review ran, another session advanced `main` to
> `5781c715`. `git diff --stat f108459a..HEAD` touches **only** `.gitignore`,
> `docs/` and `tasks/` - no `src/`, no `tests/` - so every citation below still
> resolves against the working copy as well as against `git show f108459a:<path>`.

Working tree over the seven scoped files was clean at HEAD before every mutation
and clean again after every revert (`git status --porcelain -- src/ tests/` empty).

## Verdict

**APPROVE-WITH-FIXES.**

C1, C5 and C6 all landed as D505 ruled. The prefactor is real and
behaviour-preserving, red-before-green is in git history for both work packages,
every guard I mutated at the observable seam died, and the full suite, ruff and
the hygiene gate are green. The one substantive finding is a **record** defect:
DE-57 defers pinning C1's third consumer on a justification that measurement
refutes, and the production path is genuinely unguarded (MUT-L survives). The
three minors are behavioural side effects of routing new announcements through
`FeedReconnected`, all confined to opt-in replay or to alert volume.

**No escalation to `opus-reviewer` at max is warranted on the stated grounds:**
this change touches no irreversible operation, does not span a whole plan, and
does not reach the live trading or emission path. It does reach the *monitoring
alert* path (see MINOR-1 and MINOR-2), which is adjacent but not the same thing.

## Cull

**17 raw hypotheses -> 4 verified findings + 1 nit folded -> 11 refuted, 1 open question.**

Every refuted hypothesis is kept below with the reason, per the brief.

## Findings

### MAJOR-1 - DE-57's deferral rests on a claim that measurement refutes, and the path it leaves unguarded is real

**VERIFIED by command.** `docs/work-inventory.md:730` (DE-57);
`src/booksmart/indicators/liquidity/heatmap.py:259` and `:272-310` at `f108459a`.

DE-57 defers pinning the third consumer of the threaded stamp
(`self._refresh_key_levels(mid_price, timestamp)` at `heatmap.py:259`) on a
**doctrine** ground, not on cost. It reasons in two steps:

1. "The only accessor for the checkpoints is
   `LiquidityClusterer.get_checkpoints_serializable`, so an arm would have to
   assert through `hm._clusterer`" - which `scripts/test_hygiene.py` refuses and
   D497 rates at negative value.
2. "The seam that would work is the emitted `LiquidityKeyLevelEvent`, and
   reaching it needs a resting level to form **and then be missed across
   `level_removed_hysteresis` refreshes**, which is a key-level-formation arrange
   wrapped around a clock question."

**Step 2 is false, and it is the step the deferral turns on.** The `NEW_LEVEL`
branch of `_refresh_key_levels` publishes on **formation alone**; nothing has to
be missed and `level_removed_hysteresis` never enters. I reached the seam with
the fixtures **already in `tests/test_liquidity_frame_clock.py`** (`_cfg()` and
`_book()` verbatim, `get_resting_levels` returning `[]`), ten captures, and no
hysteresis arrangement of any kind. The stamp on the emitted event discriminates
cleanly:

```
# clean code at f108459a
captures: 10 events: 1 NEW_LEVEL: 1
stamps: ['2026-09-04T14:01:30+00:00']
expected (event clock): 2026-09-04T14:01:30+00:00
MUT-L would give     : 2026-09-04T14:00:00+00:00

# same probe, MUT-L applied (_refresh_key_levels(mid_price, bbo.timestamp))
applied src\booksmart\indicators\liquidity\heatmap.py sha 2a2916aeab75c6a3
captures: 10 events: 1 NEW_LEVEL: 1
stamps: ['2026-09-04T14:00:00+00:00']
restore src\booksmart\indicators\liquidity\heatmap.py f0914ba3ba325837
```

So one assertion on a **public bus event** - not private state, not a
`get_checkpoints_serializable` reach-in - separates the shipped code from the
mutant. The D497 objection does not apply to it, and `test_hygiene.py` would not
refuse it.

Step 1 is not false so much as self-undercut: the row itself says
"`LiquidityKeyLevelEvent.timestamp` carries the same stamp onto the bus" two
sentences before concluding the only accessor is private.

**Why it matters rather than being a bookkeeping nit.** The row's own accepted
cost is "the code is right and nothing would catch it going wrong", and that half
is confirmed: MUT-L **survived** the 195 tests in the touched files here (the row
reports 1,094 elsewhere; either way it survives). The named harm -
`maybe_record_hourly_checkpoint(timestamp.hour)` at `heatmap.py:273` never
rotating while the best quote is frozen, which is precisely the C1 freeze
condition - is a live unguarded regression surface on the 8h persistence gate.
And the row's **gate** ("a test that needs the key-level path arranged for its
own sake") now blocks on an arrange that is not required, so the row will sit
open longer than the work justifies.

**Suggested fix.** Add one arm to `tests/test_liquidity_frame_clock.py` that
drives the existing `_book()` fixture with a frozen BBO stamp and an advancing
event stamp, subscribes to `LiquidityKeyLevelEvent`, and asserts the `NEW_LEVEL`
event's `timestamp` equals the last event stamp. Then close DE-57 with the
correction, rather than leaving a row whose stated reason does not hold.

### MINOR-1 - the replay loop boundary now fires a Telegram alert and counts toward the reconnect-flapping WARNING on every loop

**VERIFIED by reading, paths traced end to end.**
`src/booksmart/feeds/simulator/replay_feed.py:131-153`;
`src/booksmart/main.py:5150-5165` and `:5897-5933`;
`src/booksmart/monitoring/service.py:1213-1267`.

`_announce_loop_restart` publishes `FeedReconnected`, which is subscribed by
`on_feed_reconnected` (`main.py:5165`). That handler does three things, and only
the second is what C5 asked for:

- `monitoring.record_feed_reconnect()` - appends to a 30-minute window and, at
  `_RECONNECT_RATE_COUNT = 2` (`service.py:297`), fires a **WARNING** Telegram
  alert "Feed reconnecting repeatedly" (`service.py:1242-1247`).
- `reset_market_runtime_state(feed_gap=True)` - the intended reset, which ends
  with `monitoring.notify_indicator_reset("reconnect")` at `main.py:5932-5933`,
  an **INFO** Telegram alert on *every* call (`service.py:1266`).
- `asyncio.create_task(_heal_bars_on_reconnect())` - a bar heal per loop.

So a short recording on `replay_loop=True` sends one INFO alert per loop and
trips the flapping WARNING on the second loop. The council asked for "an explicit
loop-boundary reset"; the implementation got the reset by reusing an event whose
handler also pages.

**Why it is minor and not major.** `FeedMode.REPLAY` with `settings.replay_loop`
is an opt-in development path (`main.py:2297-2311`), `loop` defaults to `False`
(`replay_feed.py:43`), and the only other production construction
(`scripts/replay_session.py:205`) passes no `loop`. Nothing in the deployed
configuration reaches it.

**Suggested fix.** Either carry a flag on `FeedReconnected` distinguishing a
replay boundary from a real gap, or call `reset_market_runtime_state` directly
from the replay path. Neither is urgent; a one-line note on the reachability
would also be an adequate close.

### MINOR-2 - a bridge restart plus a NATS reconnect in one incident double-fires `FeedReconnected` and trips the 2-in-30-min flapping WARNING for a single event

**ANALYTIC** (traced against `nats_feed.py:940-1034` and `service.py:1226-1248`;
I did not stage a live double-bounce).

Before this change `_announce_feed_gap`'s body had one reachable caller,
`_on_reconnected`. It now has two, and they are not mutually exclusive:

- NATS drops and comes back -> `_on_reconnected` (`:1031-1034`) -> announce #1.
- The bridge status message then reports a start time later than
  `_last_subscribe_at` (`:1081-1094`) -> `_handle_bridge_restart` -> announce #2
  at `:1003`.

A `docker compose up -d` that recreates both `nats` and `rithmic-bridge` while a
product container survives is exactly this sequence. Two `FeedReconnected` in
seconds puts `len(self._reconnect_window)` at 2, which is
`_RECONNECT_RATE_COUNT`, so a WARNING "Feed reconnecting repeatedly: 2
reconnects in 30 min" pages for what an operator experiences as one deploy.

The *resets* are idempotent and harmless; only the alert is wrong. There is a
30-minute alert cooldown (`_RECONNECT_ALERT_COOLDOWN_SECONDS`), so it cannot
storm.

**Suggested fix.** Optional. If it becomes noisy, dedupe in
`_announce_feed_gap` on a short monotonic window rather than raising
`_RECONNECT_RATE_COUNT`, which would blunt the real flapping signal.

### MINOR-3 - C6 covers a bridge PROCESS restart only; a Rithmic socket reconnect with the process alive still publishes nothing

**VERIFIED by reading, and corroborated by an in-repo docstring.**
`nats_feed.py:1076-1094` (the trigger), `nats_feed.py:554-569` (the only other
reader of the bridge `state`), `options/feeds/nats_options_feed.py:419-421`.

The only new publisher on the NATS side is reached from `_on_status_message`'s
uptime test, so it detects a **bridge process restart**. The bridge's own
`state` field (`STREAMING` / `CONNECTED`) is read exactly once, in
`wait_for_bridge_ready`, and no transition on it publishes anything. The
codebase already documents the residual class, in the callback that rides the
same trigger:

> "This fires only on a bridge PROCESS restart, detected from uptime_seconds. A
> Rithmic socket reconnect with the process alive is replayed by the bridge's own
> registries and is invisible here (D495)."
> - `options/feeds/nats_options_feed.py:419-421`

D505 C6 is worded as "a **Rithmic-side gap with NATS up** fires no reset". A
bridge-internal Rithmic reconnect is a Rithmic-side gap with NATS up, and it
still fires no reset, so one member of the named class is uncovered. The
regime deque can still straddle it and report the whole outage as one window -
the same defect C6 exists to close.

Whether D505 meant C6 to reach that class is a **scope reading** and I am not
running the scope axis; I raise it here because question 5 asked whether anything
D505 required is missing, and this is the only candidate I found. See the open
question below.

### Nit (folded, not a separate finding) - `regime_dwell_seconds` in arm 1's projection kills nothing

`tests/test_feed_discontinuity_reset.py`'s `_REGIME_KEYS` is a seven-key tuple.
Under MUT-M (`_reset_regime_state()` reduced to `_regime_frames.clear()`), the
diff pytest printed named four keys - `regime_confidence`, `signal_horizon`,
`regime_shift_ticks`, `regime_shift_basis` - and `regime_dwell_seconds` was among
the *identical* items. The commit message already admits this. It is not a
defect: the extra keys widen the contract cheaply and cost nothing. Recording it
so it is not later mistaken for evidence the dwell is pinned.

## Open questions

- **Does D505 C6 require the bridge-internal Rithmic reconnect class?** The
  council row (`docs/cob-predeploy-council.md:129`) names "a Rithmic-side gap
  with NATS up" and cites a measured straddle of `window 2700.3 / STRUCTURAL`,
  but does not say which outage produced it. If that straddle came from a bridge
  process restart, C6 is fully discharged and MINOR-3 is a new item; if it came
  from a socket reconnect, C6 is not discharged and MINOR-3 is a blocker. I could
  not settle this from the council document or from the commits. It is one
  question to the plan's author, or one query against the incident window.

## Refuted hypotheses

Kept per the brief - a refuted hypothesis is a result.

1. **"C1 is incomplete at one of the three consumers."** REFUTED by reading. The
   old local `timestamp = bbo.timestamp` was deleted outright, so all three -
   `_clusterer.add_frame` (`:246`), `DepthFrame(timestamp=...)` (`:249`),
   `_refresh_key_levels` (`:259`) - plus `_marker.on_frame` (`:262-265`) take the
   parameter. The cached BBO survives only for bid/ask/mid, which is what D505
   ruled.
2. **"An exception in a bridge-restart callback skips the announce."** REFUTED by
   reading `nats_feed.py:994-998`: each `await cb()` is individually wrapped, so
   a raising callback cannot reach the outer handler and cannot skip `:1003`.
3. **"A hanging restart callback blocks the announce."** REFUTED. Mechanically
   true (the callbacks are awaited sequentially before `:1003`), but the only
   registered callback is `options_feed.resubscribe_after_bridge_restart`
   (`main.py:2774`), which publishes only, guards on `is_connected`, and its own
   docstring says it "never raises" (`nats_options_feed.py:423-426`). No
   unbounded await exists on that path.
4. **"The early return at `nats_feed.py:952-956` loses the announce when NATS is
   down."** REFUTED. The handler is only ever scheduled from
   `_on_status_message`, which requires a delivered NATS message, so the branch
   needs a drop inside the task-scheduling race. And if NATS is down it will
   reconnect, at which point `_on_reconnected` announces anyway. No lost gap.
5. **"The `<` guard should have been `<=`."** REFUTED, and it was the right call.
   D505 explicitly ruled against it ("duplicate timestamps are legitimate"), the
   implementation respected it (`dynamics.py:169` is still `<`), and the
   exact-equality restart the guard misses is exactly what the new explicit
   loop-boundary reset covers. The two halves of C5 fit together.
6. **"Arm 1's seven-key projection of `get_summary()` is a change detector."**
   REFUTED, and this was the hypothesis I most expected to survive.
   `get_summary()` is the public seam - it is what the specialist prompt and the
   COB module read - so the regime view *is* the contract, not a mirror of the
   implementation. It reaches into no private state, and it discriminates: MUT-M
   killed it on four of seven keys. A projection of a public summary is the
   D497-endorsed shape, not the forbidden one.
7. **"Arm 4 is a tautology added to make the count look better."** REFUTED by
   mutation. MUT-T (announce moved above `if not self.loop: break`) was killed by
   **arm 4 alone** - `assert (2, 1) == (2, 0)` - with the other 21 tests passing.
   It is the only guard on the placement.
8. **"The prefactor `f232a39b` changed behaviour, so any test edit in the later
   commits is not resilience evidence."** REFUTED. The lifted block is
   byte-identical and lands at the same position in `reset_session`
   (`dynamics.py:814`); the NATS log line keeps its text byte for byte through
   the new `reason` prefix; and **no test file is touched by that commit**, which
   is the resilience result D497 asks for.
9. **"Constructor injection of `event_bus` into `ReplayFeed` is the wrong shape;
   the `add_bridge_restart_callback` precedent avoids it."** REFUTED.
   `self.event_bus = event_bus` is the established shape on the sibling feed
   (`nats_feed.py:319`) and on all three Rithmic handlers. It is optional and
   defaulted, so the eleven test constructions and
   `scripts/replay_session.py:205` are unaffected; `BaseFeed` was correctly not
   modified; and `scripts/replay_session.py` passes no `loop`, so it needs no
   bus. The callback-list alternative is a `NatsFeed`-local registration API with
   no equivalent here and one caller, so it would be a new abstraction for a
   single use.
10. **"`_last_frame_timestamp` should also be nulled by `_reset_regime_state`."**
    REFUTED. It is set on every frame at `dynamics.py:166` from the incoming
    stamp, so it is not derived state and nulling it would be wrong.
11. **"Arm 3's `hm._record_recent_removed_level(...)` arrange trips
    `scripts/test_hygiene.py`."** REFUTED by running the gate. Hygiene refuses an
    *assert* on another object's private state, not an arrange, and D497
    explicitly permits a private arrange. The gate ran clean over
    `b5f96315~1..f108459a` with a control proving it actually scored both new
    files (172 and 121 added lines seen, findings `[]`).

**Also considered and reported as MINOR-3 rather than refuted:** the
bridge-state-transition gap.

**Considered and deliberately not filed as a finding:**
`LiquidityHeatmap.reset_session()` (`heatmap.py:164-165`) resets only the marker,
not `self._frames` or `_recent_removed_levels`. After a replay loop boundary the
frame clock rewinds, so `_recent_removed_reference_time()` (`:437-442`) returns a
timestamp *earlier* than the retained removed-level records; `age_s` is then
negative, `_prune_recent_removed_levels` keeps them (`:447-448`, negative is
`<= TTL`) and `_recent_removed_levels_summary` clamps to `0.0` (`:457`), so
levels removed in the previous loop report as brand new. **This is pre-existing,
replay-only, and strictly better after this change than before it** (before, the
regime state also straddled). It is outside C5's stated scope. Recording it here
so it is not re-derived, not filing it.

## What I verified

Every row is a command I ran during this review, with its actual output.

| Gate / probe | Command | Result |
|---|---|---|
| Toolset preflight (D484) | Bash wrote `scratchpad/bashprobe.txt`; PowerShell `Test-Path` | `True` - Bash and PowerShell both execute |
| Full suite at `f108459a` | `$env:PYTHONPATH="src"; python -m pytest tests -q` | **7532 passed, 1 skipped, 26 deselected in 264.60s**, exit 0 |
| Lint | `python -m ruff check --no-cache src scripts tests` | `All checks passed!`, exit 0 (re-run at review close) |
| Test hygiene | `scripts/test_hygiene.py` over `b5f96315~1..f108459a` | exit 0, findings `[]`, with a control confirming 172 + 121 added lines were scored |
| The two new files | `pytest tests/test_feed_discontinuity_reset.py tests/test_liquidity_frame_clock.py -q` | **7 passed in 1.40s** |
| Tree cleanliness | `git status --porcelain -- src/ tests/` before and after every mutant | empty every time; restore SHA matched backup SHA |

Mutants applied, run, and reverted byte-exactly:

| ID | Mutant | Result |
|---|---|---|
| MUT-M | `_reset_regime_state()` reduced to `_regime_frames.clear()` | **KILLED** by arm 1 alone (`regime_confidence 1.0 != 0.0`, `signal_horizon 'TACTICAL' != None`, `regime_shift_ticks 0.0 != None`, `regime_shift_basis 'max' != None`); 185 others passed |
| MUT-C6 | delete `await self._announce_feed_gap("Bridge restart")` | **KILLED** by arm 2 (`assert 0 == 1`); 17 passed |
| MUT-N | wrap the bridge announce in `if sent:` | **KILLED** by arm 2; 17 passed - the unconditional property is genuinely pinned |
| MUT-T | move the loop announce above `if not self.loop: break` | **KILLED** by arm 4 alone (`assert (2, 1) == (2, 0)`); 21 passed |
| MUT-O | delete `await self._announce_loop_restart()` | **KILLED** by arm 3; 3 passed |
| MUT-H | restore `timestamp = bbo.timestamp` in `on_book_update` | **KILLED**, run against the **whole suite**: exactly the three `test_liquidity_frame_clock.py` arms failed, 7529 passed. Stronger than the commit's claimed 179-test scope |
| MUT-L | `_refresh_key_levels(mid_price, bbo.timestamp)` | **SURVIVED** 195 tests in the touched files - this is MAJOR-1 |
| DE-57 counter-probe | drive the existing `_cfg()`/`_book()` fixtures 10 captures, read `LiquidityKeyLevelEvent.timestamp` | clean `14:01:30`, MUT-L `14:00:00` - dispositive, reached with no hysteresis arrange and no private-state assert |

**What I could not check.** MINOR-2's double-fire is traced through the code but
not staged against a live bridge and NATS bounce; it is labelled ANALYTIC. The
open question about C6's intended scope cannot be settled from the repository -
the council row does not say which outage produced its measured straddle.

---

# Dispositions

Written by the session that commissioned the review, on 2026-09-04, after it
returned. Every call below is a coding decision and is mine. The reviewer's text
above is left exactly as it was returned.

## MAJOR-1 - FIXED, and the deferral it attacks is closed as refuted

The reviewer is right and my DE-57 reasoning was wrong. `heatmap.py:299`
publishes `NEW_LEVEL` off `new_prices`, which is formation alone;
`level_removed_hysteresis` is read only in the removal loop below it. So the
seam needed no removal arrange at all.

`test_a_new_key_level_is_stamped_by_the_event_that_formed_it` is added to
`tests/test_liquidity_frame_clock.py`, built from the fixtures already in that
file: ten captures on a frozen BBO stamp with an advancing event stamp,
`get_resting_levels` returning `[]`, one subscriber on the bus, no private
assert. Measured both sides:

| state | event `timestamp` | file result |
|---|---|---|
| clean | `2026-09-04T14:01:30+00:00` | 4 passed |
| MUT-L `_refresh_key_levels(mid_price, bbo.timestamp)` | `2026-09-04T14:00:00+00:00` | 1 failed, 3 passed |

The three arms that were already there stay green under MUT-L, so the new arm is
what pins it rather than a duplicate of one that existed. The mutant was
reverted and `git diff --stat` on `heatmap.py` is empty.

DE-57 is closed in `docs/work-inventory.md` with the correction stated as mine,
not struck quietly. The register row records a deferral taken on reasoning I had
not run, in the same pass that paid for the expensive half by measuring the
mutant survive 1,094 tests.

## The open question - SETTLED, and the answer is neither branch

The reviewer asked which outage produced C6's `window 2700.3 / STRUCTURAL`
straddle, and made C6's discharge turn on it: a bridge process restart discharges
C6, a socket reconnect leaves MINOR-3 a blocker.

No outage produced it. The figure is PROBE 3 of leg A's own harness,
`docs/cob-predeploy-council-opus.md:46-49`, headed "forward jump inside the
retained deque (no reset fired)". It is a constructed 45 minute jump injected
into the frame deque to demonstrate the mechanism, sitting in the same fenced
block as PROBE 1's frozen BBO and PROBE 5's looping replay. It is not a
production measurement, and the council row that cites it as a "measured
straddle" is accurate about the number while reading as an incident report.

Two things follow. C6 is discharged for the class it names, because a bridge
process restart now publishes `FeedReconnected` unconditionally and the deque
cannot straddle it. And MINOR-3 is not a blocker, because nothing was ever
claimed to be covered on the strength of that number.

## MINOR-3 - REAL, and it becomes DE-58

What survives is narrower than the reviewer's blocker and wider than nothing.
C6's trigger is the uptime derived bridge process restart at
`nats_feed.py:1076-1094`. A Rithmic socket reconnect with the bridge process
alive is replayed by the bridge's own registries and is invisible to Python
(D495, and the docstring the reviewer found at
`options/feeds/nats_options_feed.py:419-421` says so in terms). NATS stays up
through it, so `_on_reconnected` does not fire either. That class of
discontinuity produces no `FeedReconnected` and therefore no regime reset.

Deferred rather than fixed because both available instruments are out of scope
for a fix batch, and the cheaper one is already blocked on a measurement this
register is holding:

- Detecting the cause needs the C# bridge to publish a socket reconnect signal
  on `rithmic.status`. That is a cross service change on the Rithmic path.
- Detecting the effect needs a tape silence threshold, which is DE-51's blocked
  measurement: the distribution of inter frame gaps per product across the
  session, the CME break and the thin Asian hours.

The second is the better instrument and the connection is worth recording: a
staleness gate keyed on the tape covers every cause at once, including causes
nobody has enumerated, and it needs the bridge to report nothing.

## MINOR-1 - RECORDED, not fixed

Reachability measured rather than argued, on the running container:

| probe | result |
|---|---|
| `docker inspect booksmart-booksmart-1` env, filtered | `FEED_MODE=nats`, `REPLAY_LOOP=false`, `REPLAY_FILE=` |
| `config.py:447` | `replay_loop: bool = False` |
| `.env.example:20` | `REPLAY_LOOP=false`, documented default |

So it is opt in twice: `FEED_MODE=replay` and `REPLAY_LOOP=true`, neither of
which production carries. Of the two alerts, the INFO is a true statement,
because indicator state genuinely was reset; only the flapping WARNING is wrong,
and it needs two loop boundaries inside 30 minutes, meaning a recording under
about 15 minutes looped by a developer running against production alert
credentials.

Not fixed because the fix's load bearing half is untestable. Routing the loop
boundary into the existing expected boundary taxonomy, where roll and daily
already sit, means a `reason` field on `FeedReconnected` and a branch in
`on_feed_reconnected`, which is a closure inside `main.py` that no test can
call. The only existing test of that handler AST parses `main.py`
(`tests/test_delta_feed_gap.py:329`), which is the change detector shape D497
rates at negative value. Shipping an untested branch on a live path event type
to correct a dev path alert is the wrong trade.

What would change it: a looping replay becoming a shipped path, such as a soak
harness or a demo mode. The reason field goes on the event then, and the loop
boundary joins roll and daily rather than counting as a reconnect.

## MINOR-2 - ACCEPTED

A recreate that bounces both NATS and the bridge fires `FeedReconnected` twice
and trips the 2 in 30 minute WARNING. The alert's statement is true: two
components did reconnect. Suppressing it means either raising
`_RECONNECT_RATE_COUNT` or coalescing on a window, and both are calibration
changes to a live alert with no measurement behind them, on an alert that fires
at most once per cooldown. One expected WARNING per deploy is the correct
output, not a false positive.

## The nit - carried, not filed

The reviewer's point that `regime_dwell_seconds` kills nothing under MUT-M is
recorded in its section above and needs nothing here. Its value is that a later
reader does not mistake the seven key projection for evidence the dwell is
pinned.
