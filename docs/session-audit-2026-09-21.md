# Session audit, 2026-09-21: three reported symptoms and a sweep for inert work

```
STATUS: investigation complete; one fix shipped, the rest is unapplied and the operator decides
LAST UPDATED: 2026-09-21, after D576 shipped as f2cdba07 and ES/NQ came back live
DONE:
  - Item 1 (signal time window) answered: no such gate exists. Measurement below.
  - Item 2 (heatmap grey) answered: one cause during trading hours, FLAG_DIVERGED. Measurement below.
  - Item 3 (sweep) answered: six inert features, one mis-binned item corrected by the operator.
  - ES/NQ three-day blackout diagnosed and ENDED. D576, commit f2cdba07, verified live.
NEXT: nothing is running and nothing is dispatched. The open items are decisions, listed at the end.
DECIDED:
  - The ES/NQ pin is a stopgap with a removal trigger, not a repair (D576).
  - The heatmap NO_MID reading was MINE and was wrong; the control refuted it. Recorded in
    tasks/lessons.md, 2026-09-21, and corrected in full below rather than quietly.
OPEN: the four decisions at the end of this file. None of them is blocked on further measurement.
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
