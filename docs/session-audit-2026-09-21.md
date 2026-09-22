# Session audit, 2026-09-21: three reported symptoms and a sweep for inert work

```
STATUS: investigation complete; two fixes shipped, the rest is unapplied and the operator decides
LAST UPDATED: 2026-09-22, after the trajectory half of the state system was measured dark
DONE:
  - Item 1 (signal time window) answered: no such gate exists. Measurement below.
  - Item 2 (heatmap grey) answered: one cause during trading hours, FLAG_DIVERGED. Measurement below.
  - Item 3 (sweep) answered: six inert features, one mis-binned item corrected by the operator.
  - ES/NQ three-day blackout diagnosed and ENDED. D576, commit f2cdba07, verified live.
  - Item 4 (hedging direction states) answered 2026-09-22: produced and persisted, collapsed
    five-to-three at BOTH serializers to a written spec. Measurement below.
  - Item 5 (magnets and liquidity state events) answered 2026-09-22: two different answers, one
    of them a standing operator ruling. Measurement below.
  - Item 6 (cross-product tape-stall) BUILT 2026-09-22 on the operator's greenlight. Red ec59e844,
    green below it. 11 of 12 mutants killed, the survivor equivalent by construction. D580.
  - Item 7 added 2026-09-22 after the operator corrected the framing: both state systems were
    wanted as inputs to the SIGNAL and BRIEF pipelines, not as UI. Both are wired into all five
    prompt builders. Two narrowings and one cleared false alarm, measured below.
  - Item 8 added 2026-09-22: TRAJECTORY, the fourth Finding field, was deferred in July to a
    future planning decision, went dark at 2674b903 on 2026-08-04, and every card since says
    "steady". Never planned. Measurement and design inputs below.
NEXT: the operator picks the scope of the trajectory plan (open decision 8), then plan mode with
  a spec at tasks/state-system-trajectory-2026-09-22.md carrying a Premises table drawn from
  item 8. Nothing is running and nothing is dispatched.
  The item 6 detector is committed and inert until the next Docker image build deploys it.
DECIDED:
  - The ES/NQ pin is a stopgap with a removal trigger, not a repair (D576).
  - The heatmap NO_MID reading was MINE and was wrong; the control refuted it. Recorded in
    tasks/lessons.md, 2026-09-21, and corrected in full below rather than quietly.
  - The item 6 root cause first written here was ALSO mine and ALSO wrong: the cause is two
    unfiltered queries, not the bar-freshness proxy. Corrected in place below and in D580.
  - Nothing in items 4 and 5 is filed as a defect. Each is either a written spec or a ruling, so
    each is a product decision and goes back to the operator rather than being fixed here.
OPEN: the eight decisions at the end of this file. None of them is blocked on further measurement.
```

**What this file is.** The operator asked on 2026-09-21 whether anything from the session had been
recorded, and the honest answer was no: three measurements, a refuted finding of mine, and the root
cause of a live three-day outage existed only in a context window. AGENTS.md classes that as an
incident to raise rather than a task to schedule, so this is the artifact that should have been
written as the work happened.

---

## Item 1. Signals emitted outside their intended window

**The premise is wrong, and it is wrong in the operator's favour: there is no time-of-day gate on
signal emission, so there is nothing to remove.**

The emission predicate is `src/booksmart/episodes/ledger.py:447-459`:

```python
return EmissionDecision(
    side=side,
    at=at,
    emit=enabled and conviction_met and is_new,
    ...
)
```

`emit` carries three terms and none of them is a clock: the breaker being enabled, conviction
meeting the threshold, and the confirmation being fresh and unspent.

**Why it looked like there was one.** The killzone scheduler exists and is real, but it partitions
the day rather than gating it. `src/booksmart/killzones/scheduler.py:133` says so in its own
docstring, *"Four-session model (continuous 24h, no OFF_HOURS band"*, and the class exposes only
`get_current_session` and `session_start`. **There is no `is_killzone_active` method to call.**
`src/booksmart/products/templates.py:14-16` records that the `killzones` config section was dropped
outright by the reconciliation spine (OD-1), leaving no mutator and no section.

**The one real time-dependent behaviour is a feed gate, not a signal gate.**
`market_hours_feed_supervisor` (`src/booksmart/main.py:6129-6175`) disconnects the feeds when
`market_data_allowed(now)` is false. No prints arrive, so no signals form. That is the market being
shut, not a policy.

📏 **Measured**, 193 signals since 2026-09-01, by killzone and by distinct UTC hour within it:

| session | signals | hours covered |
|---|---|---|
| ASIA | 41 | 7 of 7 |
| LONDON | 40 | 6 of 6 |
| NEW_YORK | 106 | 8 of 8 |
| SYDNEY | 5 | 1 of 3 |

Only 21Z and 22Z are empty, which is the CME maintenance break and follows from the feed supervisor
above. So the observation that signals arrive at any hour is correct, and it is the designed
behaviour.

🔑 **The real lever, if the goal is more signals, is a budget and not a clock.**
`src/booksmart/signals/episode_emission.py:37` sets `DEFAULT_MAX_PER_SESSION` from
`LedgerConfig().max_emissions_per_session`, pinned at **3** by
`tests/episodes/test_ledger_config.py:212`. That is three emissions per product per killzone, and it
is the only surviving per-session constraint. It was confirmed live in both recreated containers on
2026-09-21 (`episodes.ledger_priors` logs `max_emissions_per_session: 3` for ESZ6 and NQZ6).

---

## Item 2. Vertical grey areas in the heatmap

**Confirmed visually on the live GC chart and in the stored frames. During trading hours there is
exactly one cause, `FLAG_DIVERGED`, and the fix for it is scoped and unshipped.**

The render rule is `frontend/src/features/heatmap/engine/renderState.ts`, and its own comment names
the complaint:

```ts
const UNCONFIRMED_FLAGS = FLAG_UNCONFIRMED | FLAG_SUSPECT | FLAG_DIVERGED;
export const NO_BAND_FLAGS = FLAG_UNSEEDED | FLAG_NO_MID;
```

> "DIVERGED rides the monotone rollup up the tier ladder (`sampler.py`), so a scar here paints over
> most of a zoomed-out pane."

`columnTreatment` checks `NO_BAND_FLAGS` **before** `UNCONFIRMED_FLAGS`, so a column carrying both
renders `empty`, not `unconfirmed`. Any measurement that ignores that precedence double-counts.

📏 **Measured on GCZ6 for 2026-09-18, open hours only (00:00 to 21:00Z), honouring the precedence:**

| tier | columns | empty | dimmed (DIVERGED) |
|---|---|---|---|
| 0 | 75,339 | 0.1% | 0.5% |
| 1 | 18,837 | 0.1% | 1.3% |
| 2 | 4,709 | 0.1% | 3.8% |
| 3 | 1,177 | 0.0% | 10.4% |
| 4 | 295 | 0.0% | **24.7%** |

**Zoomed in it is negligible; zoomed out a quarter of the pane stops being real.** The amplifier is
the monotone flag rollup at `src/booksmart/heatmap/sampler.py:443-445`, where
`tier_state.flags |= flags & _MONOTONE_FLAGS` and `_MONOTONE_FLAGS` (`:49`) includes
`FLAG_DIVERGED`: one diverged source in a tier's input window marks the whole aggregated column, and
the effect compounds at each of the five tier periods (1, 4, 16, 64, 256 s). `FLAG_SUSPECT` is 0.0%
at every tier and contributes nothing.

**This is HC1b stage 3's target and stage 3 never shipped.**
`tasks/heatmap-continuity-2026-09-07.md` records HC1 withdrawn, stages 1 and 2 shipped, and stage 2
as *"observation only. No flag rule changed and no rendered pixel moved"*. The threshold that would
stop a single diverged source marking a whole tier is the unbuilt part.

⚠️ **The code is live; this is not deploy lag.** Image built 2026-09-14T16:34:44Z with zero newer
commits under `src/booksmart/heatmap`.

### ⚠️ A finding of mine that the control refuted, kept visible rather than deleted

I first reported a **flat ~10% `FLAG_NO_MID` floor at every tier** as a second, undiagnosed cause,
and said it was absent from every existing record. The second half was true and the finding was
wrong.

`FLAG_NO_MID` is set when `_resolve_mid` (`sampler.py:339-370`) exhausts its whole chain: no BBO
with both sides positive, no bids, no asks, and the 64-second carry (`:98`) expired.
`column.py:157-161` then writes the header-only frame that `columnTreatment` paints `empty`.

📏 **The control, by hour, GCZ6 tier 0, 2026-09-18:**

| 00Z to 20Z | 21Z | 22Z | 23Z |
|---|---|---|---|
| 0.0% | 98.2% | 100% | 100% |

**2026-09-18 was a Friday.** The band is the weekend close. Restricted to open hours the figure is
**0.1%**, which is why the table above reads as it does. There is no floor, the book really was
empty, and the chart was reporting that correctly.

🔑 This is the exact failure AGENTS.md documents under *an absence is not a finding*: the healthy
case produces precisely the observation that was read as a fault. The rule was in the file, the
instrument was one `group by`, and I ran it only after the operator asked what the finding was
about. Recorded in `tasks/lessons.md`, 2026-09-21.

---

## Item 3. Sweep for work that shipped inert

**Six confirmed. The dominant pattern is a per-service `docker-compose.yml` flag staged as a
deliberate one-product rollout that then never rolled forward.**
`tests/test_compose_rollout_flags.py:40` enumerates three of them as a set, so the staging was
designed; the follow-through is what is missing.

| # | Feature | Evidence | State |
|---|---|---|---|
| 1 | ES/NQ roll gate | `docker-compose.yml:138`, `:239` | `ROLL_GATE_ENABLED: "false"`. **Root cause of the three-day blackout.** See D576 and D574 |
| 2 | Live 20 Hz heatmap tail | `:205-206` | `HEATMAP_LIVE_ENABLED` + `HEATMAP_SAMPLE_INTERVAL_MS: "50"`, **NQ only**. GC and ES never received it |
| 3 | ES book re-seed | `:133` | `BOOK_RESEED_ENABLED: "false"`; GC and NQ are `true`. ES staged as "the control" on 2026-08-21 and left there |
| 4 | Resting-orders column | `src/booksmart/indicators/liquidity/cob.py:66` | Size floor lifted, `block_window_dollars` window not, so the column still clips |
| 5 | Option strike-band trim | — | Python half undeployed |
| 6 | NQ options poll | — | About 5 rows/day against about 21 expected |
| 7 | Liquidity state transitions | `src/booksmart/indicators/liquidity/dynamics.py:556` | Published on the bus, no serializer, no table, no subscriber. Added 2026-09-22, see item 5b |

### ✅ One item the operator corrected, and the correction stands

I originally listed the NY-open freeze fix as a seventh inert feature, on the evidence that
`push_disagreement` appears in **0** files under `src/`. The count is right and the classification
was wrong. `tasks/platform-freeze-fix-plan-2026-09-18.md` is a **complete, twice-reviewed plan**
whose status block reads `STATUS: complete`, whose review is closed at two rounds under D564, and
which ends:

> "This plan is not applied. The operator decides."

Its CONTRACT block is deliberately undated because the operator dates it before the first
implementation commit. That is the process working, not a feature that shipped dead. It is removed
from the inert list.

### ⚠️ A sweep finding that a spot-check refuted

A subagent reported `AI_NARRATIVE_ENABLED` as still off, reasoning from `src/booksmart/config.py:332`
(`narrative_enabled: bool = False`) and `.env.example:170`. **All three running containers carry
`AI_NARRATIVE_ENABLED=true`.** The 2026-09-14 order did land. This is the premise trap `diagnose`
Phase 2 names: resolve values from the running process, never from a file you found.

---

## The incidental finding, which was the most urgent thing in the session

**ES and NQ had been dark for three days and nothing had reported it.** Diagnosed, fixed and
verified the same day. Full record in **D576**; shipped as `f2cdba07`.

The part that outlives the fix: **no product here can roll itself.** GC survives on a hand pin, and
that pin is also what makes GC's armed roll gate inert. ES and NQ now carry pins of the same shape,
so all three are hand-rolled and **every pin is a dated bomb** with `days_until_roll=82`.

⚠️ **Arming the roll gate is blocked on D574**, which records that at a live roll the signal tracker
crosses new-contract prints against old-contract signals, producing false TARGET_HIT/STOP_HIT
publications and zombie signals that never receive an outcome. D574's own trigger names arming
`ROLL_GATE_ENABLED` on ES and NQ as the event to fix it before.

---

## Item 4. The direction states, "strong bullish" and the rest

**Computed, persisted, and then collapsed from five values to three at the wire. Both the live path
and the history path do it, deliberately, to a specification written in the backend-frontend
connection plan. The dashboard is incapable of showing "STRONG_BULLISH" because it is never sent
one.**

The producer is `HedgingDirection` (`src/booksmart/core/types.py:60-65`), five members:
STRONG_BULLISH, BULLISH, NEUTRAL, BEARISH, STRONG_BEARISH.

📏 **Measured**, `public.hedging_pressure`, all rows, by product:

| product | NEUTRAL | BULLISH | BEARISH | STRONG_BULLISH | STRONG_BEARISH |
|---|---|---|---|---|---|
| GC | 1,183 | 561 | 372 | 18 | 73 |
| ES | 1,296 | 297 | 405 | 11 | 61 |
| NQ | 312 | 65 | 73 | 3 | 5 |

So the strong states are real, rare, and stored. Newest strong reading: GC STRONG_BULLISH
2026-09-10, ES STRONG_BULLISH 2026-09-03, NQ STRONG_BULLISH 2026-09-21.

**Where they are lost, and it is two places doing the same thing on purpose:**

- `src/booksmart/websocket/serializers.py:353-362`, `_map_hedging_direction`, maps
  `STRONG_BULLISH → "BULLISH"` and `STRONG_BEARISH → "BEARISH"` before the live publish.
- `src/booksmart/websocket/history_api.py:446-449`, `_HEDGING_DIRECTION_HISTORY_MAP`, repeats
  exactly that mapping so a history replay agrees with the live stream.

🔑 **Phase 0 found the origin, and it changes this from a defect to a decision.**
`docs/archive/backend-frontend-connection-plan.md:176` specifies it in as many words:

> "`HedgingPressureUpdate.direction`: map `STRONG_BULLISH` → `BULLISH`, `STRONG_BEARISH` → `BEARISH`"

The code implements its spec. Nothing drifted.

✅ **The frontend is already built for the five-state vocabulary, which is what makes reversing this
cheap.** `frontend/src/shell/HedgingStrip.tsx:218` renders the direction string verbatim into a
badge, and `dirVariant` (`:55-59`) colours by `dir.includes('BULL')` / `includes('BEAR')`, so
`STRONG_BULLISH` already resolves to the bull variant with no frontend change at all. Deleting the
two Python maps is the whole of it. The one thing to check by eye is badge width, since
`STRONG_BEARISH` is five characters longer than anything the strip has rendered so far.

---

## Item 5. The resting-liquidity states, "magnets" and the transitions

**Two separate things behind one question, with two different answers. The five-state marker is
live and deliberately unlabelled on screen by the operator's own ruling. The state-transition event
is live and consumed by nothing at all.**

### 5a. The five-state marker: shipping, and ruled not to have a UI surface

F16's five states are MAGNET_TARGET, DEFENDED_LEVEL, INTEREST_FADING, PULL_UNFILLED and ABSORPTION,
produced in `src/booksmart/indicators/liquidity/dynamics.py`.

📏 **Measured**, `public.liquidity_dynamics`, rows in the 24 hours to 2026-09-22 06:00Z:

| product | DEFENDED_LEVEL | ABSORPTION | PULL_UNFILLED | MAGNET_TARGET | INTEREST_FADING |
|---|---|---|---|---|---|
| GC | 417 | 249 | 226 | 199 | 206 |
| NQ | 254 | 52 | 220 | 105 | 93 |
| ES | 115 | 115 | 24 | 19 | 17 |

2,311 rows in 24 hours, all five states on all three products. The producer is healthy.

**It reaches the browser, too.** `serializers.py:292` puts `marker_state` on the live wire,
`history_api.py:387` serves it from history, and `frontend/src/types/events.ts:208` types it.

**What the browser does with it: nothing.** `frontend/src/features/orderflow/tapeEvent.ts:182`
reads `raw.implication` only, collapses it to a `bull` / `bear` / `neut` badge colour, and sets
`badgeLabel: eventType`. So a tape row says STACKING in green; it never says MAGNET_TARGET.
Outside mocks and tests, `marker_state` is referenced by no frontend code.

🔑 **That is the operator's own ruling of 2026-08-22, not a gap.** `tasks/operator-rulings.md:1223`
records the §7.2 go-ahead and its scope boundary as:

> "colour by `implication`, contract/types gain `marker_state`/`distance_ticks`, NO new UI surface
> without the operator"

Executed the same day in `e2711f69` and `384e3761`, with decision rows D369 and D370. The state name
is on the wire precisely so a surface can be added later without a backend change. Adding that
surface is the decision the ruling reserved.

### 5b. The state-transition event: published into a void

`LiquidityStateTransitionEvent` (`core/types.py:635-644`) fires when a level's marker state
*changes* - DEFENDED_LEVEL to ABSORPTION is a defence that started getting eaten, MAGNET_TARGET to
DEFENDED_LEVEL is a far target that price walked up to and found defended. It is published with
`event_bus.publish_sync` at `indicators/liquidity/dynamics.py:556`.

📏 **Measured** by grep over the whole repo, excluding `graphify-out/`: the type name appears in
**five files**. Its definition, its producer, one test, and two documents. Within `src/` it is
**two** files, the definition and the producer.

There is no serializer for it, no registration in `websocket/server.py`, no database table, no
frontend type, and no subscriber anywhere in `src/`. It is computed correctly, tested with five
arms and six mutants (`4c5a7098` red, `16af2a36` green, per
`tasks/signal-redesign-implementation-plan-2026-08-22.md:293-327`), published many times a day, and
received by nobody.

⚠️ **This is the one item of the two that no ruling covers.** The plan that built it calls it "P1
item 1, FIRST HALF"; the second half turned out to be an unrelated feature, so the consumer this
producer was built for never arrived. It belongs on the inert list as **item 7**.

---

## Item 6, raised here rather than found: the tape-stall alarm cannot see one dark product

Carried over from the ES/NQ blackout below, because it is the reason nobody was told.

⚠️ **CORRECTED 2026-09-22. This section first said the alarm slept because ES and NQ lost bars and
tape together, so the bar-freshness market-open proxy suppressed it. That is wrong, and it is the
wrong half of the code.** The proxy never got a chance to suppress anything, because **neither query
behind the detector filters by instrument**. `_load_tape_age_seconds` reads `MAX(ts)` across all of
`public.trades` and `_load_bars_age_seconds` reads `MAX(timestamp)` across all of
`public.minute_bars`, so with GC printing normally the global live-tape age read 1.96 s throughout
the blackout and `tape_age > 3h` was never true. The detector could not have fired whatever the
proxy did. Measured, and recorded in full in **D580**.

`tape_is_stalled` itself is correct for what it was built for, which is the 2026-08-19 case where
persistence stopped for every product at once. It is a spine-level detector, and it was read here as
a product-level one.

🔑 **The discriminator is free and unused: the other two products.** The three share one spine, so
at any instant they are open or shut together. One product dark while two carry tape is a fault and
cannot be a closure; all three dark at once is a closure. That replaces bar freshness as the
market-open proxy and needs no new data, only a `GROUP BY instrument`.

✅ **FIXED 2026-09-22.** `tape_is_dark_against_peers` pages CRITICAL when this product's live tape is
over 45 minutes old while another product printed inside 10 minutes. 45 minutes is 3x the worst
healthy divergence over 30 days and sits under the 48-minute run a contract's own expiry produces,
so the 2026-09-18 blackout would have paged about 45 minutes in rather than never. Red `ec59e844`,
green `08bfbab3`, D580; 11 of 12 mutants killed and the survivor equivalent by construction. ⚠️ **It ships on the next Docker image build, not before**: `src/` is baked in, so the deploy
is what arms it.

---

## Item 7. Are both state systems wired into the signal and brief pipelines?

**Added 2026-09-22 after the operator corrected the framing of items 4 and 5: both were wanted as
inputs to the signal and brief pipelines rather than as UI surfaces. Measured against that question
instead, and the answer is yes for both, with two narrowings and one thing that looked wrong and is
not.**

Every prompt this system builds passes through one function, `_format_context_sections`
(`src/booksmart/ai/prompt_builder.py:1018`), called by all five builders: `build_signal_prompt`
(`:394`), `build_brief_prompt` (`:504`), `build_daily_brief_prompt` (`:599`),
`build_weekly_brief_prompt` (`:658`) and `build_confirmation_prompt` (`:715`). So a state that
reaches that function reaches signals and every brief, and one that does not reaches none of them.

| state system | into all five prompts | into the mechanical vote |
|---|---|---|
| Hedging direction, 5 values | ✅ verbatim, `prompt_builder.py:1819` | ⚠️ collapsed to 3, `mech_dimensions.py:673-678` |
| F16 marker state, 5 values | ✅ per entry, `prompt_builder.py:1560-1585` | ✅ gates two consumers |

**Narrowing 1, the vote sees three values where the prompt sees five.** `_HEDGING_BIAS` maps
STRONG_BULLISH and BULLISH both to LONG, STRONG_BEARISH and BEARISH both to SHORT. The model reading
the prompt sees "Direction: **STRONG_BULLISH**"; the deterministic options vote cannot tell it from
BULLISH. This is a second collapse, independent of the wire collapse in item 4 and in a different
file, so deleting the two serializer maps would not touch it.

**Narrowing 2, NQ's options dimension is dark most of the day, by design.** 📏 Measured over
`booksmart_data.staging_specialist_findings` since 2026-09-21 00:00Z, which is after the ES/NQ
blackout, so the blackout is not in the sample:

| product | inside 14-20Z healthy/degraded | outside healthy/degraded |
|---|---|---|
| ES | 7 / 0 | 21 / 3 |
| GC | 7 / 0 | 22 / 2 |
| NQ | 7 / 0 | **0 / 24** |

NQ is perfectly healthy inside the window and completely degraded outside it, failing
`hedging_data_stale` and `no_own_input`. That is the documented `rth_only=True` at
`src/booksmart/products/nq.py:86`: NDX options trade RTH only, so `is_poll_window_open`
(`options/feeds/cboe_feed.py:183-190`) is shut 09:15-16:30 ET and nothing feeds the dimension. It is
the T20 trap in AGENTS.md rather than a new fault, and the liquidity dimension is 6% degraded on all
three products in the same window, so nothing else is starved.

✅ **Checked and cleared: ABSORPTION_WALL fired 0 times in 7 days, and that is healthy.** The other
liquidity states are busy in the same window - BREAKOUT 192, TWO_SIDED 130, CONTINUATION 4 - so a
flat zero looked like a dead branch. The control says otherwise: `public.absorption_events` holds 96
HELD and 9 REJECTED events over those 7 days across 5 contracts, about 3 a day per contract spread
over many price zones, while `_absorption_wall` requires two or more HELD entries **at the same
`level_price_zone`** inside one context window. The state is rare because the doctrine it encodes is
repetition at one level, not absorption anywhere. No key mismatch either: `level_outcome`
(`indicators/liquidity/heatmap.py:665-669`) is computed from book depth as UNKNOWN / BROKEN / HELD
and is not the `absorption_events.outcome` column.

---

## Item 8. "Weakening" is the fourth Finding field, and it has been dark since 2026-08-05

**Added 2026-09-22, after the operator read item 7 and asked whether the state system had ever been
planned. The STATE half was planned and is live. The TRAJECTORY half was explicitly deferred in July
to "a FUTURE planning decision", went dark when the mechanical classifiers landed in August, and
that decision was never taken. Every signal card since has said "steady".**

A Finding is STATE + bias + **trajectory** + level. Trajectory's vocabulary is STRENGTHENING /
FADING / REVERSED / STABLE / CHOPPY (`src/booksmart/ai/specialists/contract.py:29`). "Weakening" in
the operator's words is FADING.

📏 **Measured**, `booksmart_data.staging_specialist_findings`, all rows: 19,959 total, **5,139 carry a
trajectory**, first 2026-06-29 07:36Z, **last 2026-08-05 07:16Z**. Every row since is NULL: 5,250
between 08-15 and 09-01 and 5,994 in the mech era. So the LLM specialists carried it and the
mechanical ones never have.

🔑 **Cause, by commit.** `2674b903` (2026-08-04 08:05+02:00, "Add mechanical svi dimension
classifier") introduced `_mech_finding` with `trajectory=None` and the docstring "trajectory stays
unset because ctx carries no deterministic one" (`mech_dimensions.py:86-94`). That is true as
written: every classifier reads only the current cycle's `ctx` (`ctx.get("svi")`, `ctx.get("delta")`,
`ctx.get("hedging_pressure")` and so on), and nothing in `src/booksmart/ai/` holds a prior panel.

🔑 **Where it was deferred, and why "was this planned" is answered no.**
`tasks/mech-directive-build-sheet.md:10`, July 2026: *"the operator is deliberately undecided on
mechanizing trajectory reads; their fate is a FUTURE planning decision taken on this sheet's shadow
evidence."* No later plan, ruling or decision row picks it up: `trajectory` is absent from
`tasks/operator-rulings.md`, from the 2026-08-21 workspace plan, from both August diagnoses, and
the only `docs/work-inventory.md` hit is M3 note 2 (`:1904-1906`), which records the LLM-era value
as load-bearing: *"trajectory carries 'weakened'/'strengthening'/'fading'"*.

**What it costs, live:**

- `mech_directive.py:162` renders `_TRAJ_WORD.get(f.trajectory or "", "steady")`, so the nine KEY
  EVIDENCE sentences that interpolate `{traj}` (svi TRENDING/DRIFT ×4, delta TRENDING and UNREWARDED,
  liquidity CONTINUATION and BREAKOUT, large_trades CONTINUATION) all say "steady" whatever the tape
  is doing. 📏 Since 2026-09-01: **566 of 999** staging briefs contain "is steady"; **0** contain
  any other trajectory word. (A regex for the other four words returned 91 rows, every one the SVI
  CHOPPY *state* sentence "is choppy with no coherent direction", not a trajectory.)
- `fusion.py:444-445` renders `trajectory="None"` into the panel block the signal and brief LLM
  reads, on every leg.
- `history_api.py:720` puts the null on the wire; the Intel design (`tasks/intel-app-design-2026-09-01.md:347`)
  parses `trajectory` and does not render it, so nothing on screen is wrong, it is simply absent.
- `signals/repository.py:651` persists it, so a fix surfaces in the table with no schema change.

**Design inputs measured for the plan, none of them a decision:**

| source | what exists today | density |
|---|---|---|
| `public.hedging_pressure` | `score`, `direction`, `regime`, `regime_intensity` plus four component scores per row | ES 1.6/h, GC 1.4/h, NQ 0.3/h over 7 days |
| SVI tracker | `signed_pressure_short` and `signed_pressure_long` already computed (`svi/tracker.py:163-164`), a short-versus-long horizon | every cycle |
| Delta classifier | already reads the 15m/30m/1h ladder | every cycle |
| F16 transition event | `LiquidityStateTransitionEvent` (item 5b) fires on every marker-state change and has no consumer | many/day |
| Specialist cycles | `staging_specialist_findings` per key per product, `provider='mech'` | 0.7 to 1.05/h |

The F16 transition event is the one item in this audit with no consumer, and a liquidity trajectory
is the consumer it was built for. Item 5b and this item are one plan.

**Two side facts, recorded and not acted on:** `specialists/runtime.py:124`, the LLM-era DEFER,
used `trajectory="STABLE"` where `mech_dimensions._defer` uses `None`, so the two DEFER shapes
disagree. And `specialists/history.py:524-543` `_hedging_line` reads the last three
`hedging_pressure` rows with **no instrument filter** on a table all three products write to; whether
that function is still reached now the LLM specialists are off is not measured here.

---

## Open decisions

None of these needs further measurement. Each is the operator's.

1. **`max_emissions_per_session`**, currently 3 per product per killzone. This is the real lever
   behind item 1 and the only per-session constraint that exists. Raising it is a one-line config
   change with a pinning test to follow.
2. **HC1b stage 3**, the unshipped threshold that stops one diverged source marking a whole tier.
   It is the entire remaining cause of item 2 during trading hours, and it is already scoped.
3. **D574 then the roll gate**, which together are the only route off permanent hand-rolling before
   the December expiry.
4. **The five remaining inert flags** (items 2 to 6 above). Each is a rollout decision rather than
   engineering work, and each currently sits in a state no decision chose.
5. **The direction collapse**, which is two independent decisions in two places. On the **wire**
   (item 4): keep the written spec, or delete the two serializer maps and let the strip say
   STRONG_BULLISH; the frontend needs no change either way. In the **vote** (item 7): `_HEDGING_BIAS`
   maps both bullish values to LONG and both bearish to SHORT, and the options STATE enum is
   `{CONTINUATION, REVERSAL, BALANCE}`, so no field of the Finding carries the strength. Either the
   vote should read strength, or the LLM prompt is deliberately the only place it lives. Both are
   wording or behaviour a trader reads, so neither is mine to take.
6. **A UI surface for the five-state marker** (item 5a), which the 2026-08-22 ruling reserved to
   the operator in as many words. The data is already on the wire and in history.
7. **What consumes the state-transition event** (item 5b), or whether it should be withdrawn. It is
   the only item in this audit that no prior decision covers. Item 8 proposes the answer: it is
   the liquidity dimension's trajectory source.
8. **The scope of the trajectory plan** (item 8). The operator said on 2026-09-22 to plan for the
   state system. Trajectory alone is the smallest plan; trajectory plus hedging strength in the
   options vote plus the transition event as liquidity's source is one concern, the time axis of
   the state system, and is my recommendation. Which of the two is the operator's call.
