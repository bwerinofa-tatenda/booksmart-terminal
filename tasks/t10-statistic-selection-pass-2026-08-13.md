# T10: the pass that was meant to pick the replacement statistic, 2026-08-13

The operator ruled option C (replace `signed_pressure_long` with a statistic that is not a nested
mean) and asked for the warm-row measurement that picks which statistic. This is that pass.

**It does not pick one, and the reason is a result rather than a failure.** No stored candidate
predicts what the DRIFT-hold branch is trying to predict, on any product. The section "What this
does to the C ruling" is the part that needs an operator decision.

Predictions were written before any number was read and are in the session scratchpad as
`t10-predictions.md`. Two were refuted and both refutations are reported below.

## Sample

`svi_metrics`, all rows, warm filter `buckets_completed >= 50`. `instrument` on this table is the
**contract**, not the product, so GCQ6 (pre-roll, last row 2026-07-30) is reported alongside GCZ6
and never pooled with it. That turned out to matter: see the sign flip in the chance-survivor
section.

| contract | rows | warm | branch-consulted | window |
|---|---|---|---|---|
| ESU6 | 1515 | 454 | 26 | 07-19 to 08-13 |
| GCQ6 | 1139 | 547 | 31 | 07-09 to 07-30 |
| GCZ6 | 1040 | 510 | 52 | 08-03 to 08-13 |
| NQU6 | 2709 | 1304 | 61 | 07-19 to 08-13 |

"Branch-consulted" is `instant_regime = 'NEUTRAL' AND flow_regime IN ('DRIFT_LONG','DRIFT_SHORT')`,
which reconstructs the `tracker.py:328` condition exactly. It is exact because `instant` is passed
**by value** into `_advance_regime_machine`, so the reassignment at `:337` is local and the
`instant_regime` column stores the pre-override classification.

## The confound I walked into, and the re-run that fixed it

The first outcome measure asked whether `flow_regime` was still the same direction family 5 closes
later. It gave 0.077 to 0.154, which reads as "the direction almost never comes back, so the hold is
hopeless".

That measure is worthless. `flow_regime` is the **output of the confirmation machine the hold branch
lives inside**. When the hold does not fire, the pending NEUTRAL confirms and the regime changes
*because* the branch declined. The measure was scoring the branch against its own consequence.

The re-run scores it against the tape instead: the mean per-bucket `signed_imbalance` over the next
5 buckets, signed by the confirmed DRIFT's direction. The regime machine does not move the tape, and
the forward window is disjoint from every backward window the candidate statistics are computed
over. Sessions are cut wherever `buckets_completed` steps backwards, and the forward window never
crosses a cut.

Same rows, honest measure: **0.350 to 0.619**, not 0.077 to 0.154. The two measures disagree by a
factor of four and only one of them is about the market.

## Finding 1: the gate is dead on all three products, not two

D218 measured `abs(long) > 0.05` firing 0 of 93 on ES, 4 of 340 on GC, 0 of 212 on NQ across all
warm rows, and read GC as the product that keeps something. On the rows where the branch is actually
**consulted**, the gate fires:

| contract | branch rows | would hold at 0.05 | median abs(long) | max abs(long) |
|---|---|---|---|---|
| ESU6 | 26 | **0** | 0.0242 | 0.0487 |
| GCQ6 | 31 | **0** | 0.0122 | 0.0352 |
| GCZ6 | 52 | **0** | 0.0255 | 0.0485 |
| NQU6 | 61 | **0** | 0.0238 | 0.0438 |

**0 of 170.** Every branch-consulted row on every contract sits below the threshold, and the maximum
across all four is 0.0487 against a gate of 0.05. GC's 4 firings do not survive the restriction to
rows where the branch runs, so `tracker.py:328-337` is dead code on **GC as well**. D218's "dead on
two of three" understates it.

Supporting distribution, warm rows: `abs(long)` p90 is 0.0344 (ES), 0.0470 (GCZ6), 0.0287 (NQ). The
0.05 threshold is above p90 everywhere. `neutral_threshold` is left `None` in every product overlay
(no `config/templates/*.yaml` sets it), so all three inherit the 0.05 default from
`svi/config.py:68`.

## Finding 2: several candidates do carry more independent information than `long`

Correlation with `abs(signed_pressure_short)` on warm rows. The magnitude scale is the right one
because the half being replaced is the magnitude test at `:330`, not the sign test at `:331-335`.

| contract | n | abs(long) | disp | run_len | flip_rate | lag1 | abs(lead_k) | abs(snr) |
|---|---|---|---|---|---|---|---|---|
| ESU6 | 454 | 0.329 | 0.183 | 0.334 | -0.129 | 0.151 | -0.122 | 0.380 |
| GCQ6 | 547 | 0.296 | 0.198 | 0.189 | -0.067 | 0.076 | -0.028 | 0.275 |
| GCZ6 | 510 | 0.363 | 0.124 | 0.292 | -0.152 | 0.017 | -0.094 | 0.317 |
| NQU6 | 1304 | 0.287 | 0.224 | 0.297 | -0.271 | 0.261 | 0.013 | 0.347 |

**Refuted prediction, and the error was mine.** I predicted `abs(long)` at 0.45 to 0.75, from the
`sqrt(short_window/long_window) = 0.447` construction floor. That floor is for the **signed** values
and I applied it to an **absolute-value** measurement. For jointly normal variables at rho = 0.447
the absolute-scale floor is

    corr(|X|,|Y|) = (2/pi)(sqrt(1-rho^2) + rho*arcsin(rho) - 1) / (1 - 2/pi) = 0.178

So the correct comparison is 0.287 to 0.363 against **0.178**, which is 1.6x to 2.0x the floor, not
below it. The direction of the original complaint survives on the magnitude scale. *Hedge that
belongs here:* the excess over 0.178 is equally consistent with volatility clustering, which inflates
`corr(|X|,|Y|)` for any two overlapping-window statistics, and this pass does not separate the two.
On the signed scale D218 already showed the warm-window correlation lands **on** the floor.

Against that 0.178 yardstick, `abs(lead_corr_k)` (0.013 to 0.122), `persistence_lag1` (0.017 to
0.261) and `imbalance_dispersion` (0.124 to 0.224) are all at or below it, so each carries more
information independent of `short` than `long` does.

**Two candidates are disqualified here.** `abs(snr)` scores 0.275 to 0.380, the highest of the seven
and above `abs(long)` itself on ES and GCZ6, which is expected because it is short-window pressure
divided by dispersion, the same fact renormalised. My predicted magnitude for it (> 0.7) was also
wrong for the same absolute-scale reason, but the ranking held. `run_length` has median 2 on all four
contracts with p90 of 4 to 5, so its median is its mode and any median-split or threshold on it is
decided inside a tie.

## Finding 3: nothing predicts the outcome, and the control is what proves it

Forward-flow continuation, un-confounded measure, branch-consulted rows with a full forward window:

| contract | branch rows | **sessions** | flow continues | mean forward signed imbalance |
|---|---|---|---|---|
| ESU6 | 21 | 6 | 0.619 | +0.02064 |
| GCQ6 | 29 | 8 | 0.483 | +0.00408 |
| GCZ6 | 40 | 13 | 0.350 | -0.02178 |
| NQU6 | 57 | 13 | 0.421 | -0.00482 |

**The control.** The same forward measure on *every* warm directional row, not only branch rows:

| contract | warm directional rows | flow continues | branch rows minus control |
|---|---|---|---|
| ESU6 | 65 | 0.492 | +0.127 |
| GCQ6 | 97 | 0.557 | -0.074 |
| GCZ6 | 125 | 0.400 | -0.050 |
| NQU6 | 143 | 0.371 | +0.050 |

Both signs appear and the mean difference is about +0.01. **Being in the branch-consulted state
carries no information about forward flow beyond being in a directional regime at all**, and both
rates sit near a coin flip. ES's 0.619 is the furthest from 0.5 and at 6 sessions its standard error
is about 0.204, so it is 0.6 standard errors out.

The session column is the reason the row counts must not be used as n. Consecutive `svi_metrics` rows
share 49 of their 50 buckets, so the effective sample is 6 to 13 sessions per contract, exactly as
D218 established when it resolved 93/340/212 warm rows into 6/15/7 sessions.

### The median splits, and the chance-survivor arithmetic that reads them

28 splits were computed (7 candidates x 4 contracts). At 6 to 13 sessions per contract, split in
half, the standard error on a margin is roughly **0.41** (ES, GCQ6) and **0.28** (GCZ6, NQU6). Under
a pure null, about 9 of 28 margins should exceed one standard error. **Observed: 5.** Fewer large
margins than chance alone produces.

No candidate holds its sign across the four contracts except `run_length`, whose margins are +0.536
on ES and then +0.033, +0.100, +0.085, so the consistency is carried entirely by the noisiest cell
of the noisiest contract, on the statistic whose median is a tie.

**The cleanest single piece of evidence is the GC pair.** `abs(lead_corr_k)`, the candidate with the
best independence score, produces a margin of **-0.381 on GCQ6 and +0.400 on GCZ6**. Same product,
same config, same code, two contracts, two of the largest margins in the table, opposite signs. That
is what a chance survivor looks like, and it is only visible because the roll split GC into two
pools. Pooling GC would have shown one moderate margin and read as a weak signal.

## What this does to the C ruling

C was ruled on the strength of "the pair should carry two facts instead of one fact twice". That
argument is untouched and the pass supports it: `abs(lead_corr_k)`, `persistence_lag1` and
`imbalance_dispersion` all carry more information independent of `short` than `long` does.

What the pass removes is C's case **for the hysteresis branch specifically**. Rewiring
`tracker.py:330` to one of these would be choosing a threshold on a statistic that has no measured
relationship to the thing the branch predicts. That is the D205 mistake one level up: D205 picked a
number from a contaminated sample, and this would pick a *statistic* from an unmeasured one.

So the ruling splits cleanly, and only the second half needs a new decision:

- **C stands for the export and telemetry surfaces**, and the surface is narrower than first
  written here. ⚠️ **Correction, 2026-08-13, same day.** An earlier revision of this section said
  `context_engine.py:288` exports `svi_signed_pressure_long` "and nothing else from the pair into
  the AI snapshot, so the prompt sees the redundant member and never sees `short`". That is wrong,
  because there are **two** SVI exports on `ContextEngine` and it named only one:
  - `context_engine.py:142` sets `context["svi"] = await self.svi_tracker.get_current_state(...)`,
    the **whole** dict, so `signed_imbalance`, `signed_pressure_short` and `signed_pressure_long`
    are all in the live context (`tracker.py:582-584`). `prompt_builder.py:2167` reads
    `signed_pressure_short` from it, and `trigger.py:127` reads `signed_pressure_long`.
  - `context_engine.py:288` is inside `capture_session_snapshot` (`:251`), a **previous-session**
    capture held as `_previous_session_snapshot` (`:115`). That one picks three fields, and `long`
    is its only pressure term.

  So the live prompt does see `short`. What sees only `long` is the session-over-session recap at
  `prompt_builder.py:916-929`, which prints `- SVI: {regime} (long pressure ..., lag1 ...)` behind
  an `if svi_pressure is not None` guard, so demoting `long` drops that whole line from the recap
  rather than degrading it.

  **And `long` has a real argument in that one place**, which it has nowhere else: the recap wants a
  session-scale summary, and `long_window = 50` spans 4.2 to 5.6 h at median bucket duration against
  a session of 6 to 8 h, where `short`'s 10 buckets span 0.84 to 1.12 h. *The hedge that belongs
  here:* the capture happens at a session boundary, and this row's own depth finding is that the
  long window is often not full (13 of 19 ES and 14 of 21 NQ sessions never reach depth 50), so it
  is the right **shape** for the recap while frequently not being a 50-bucket window in fact.
- **C is not yet justified for `tracker.py:330`.** The branch is dead on all three products
  (0 of 170) and no stored statistic is shown to predict continuation.

**Recommendation for the branch: option A, in the count-based form the register already describes.**
Replace `long_still_directional` with N consecutive NEUTRAL instants before a confirmed DRIFT is
released. A count is a policy knob about how sticky a regime should be, not a prediction, so it needs
no calibration against an outcome this data cannot supply. Given that forward flow after a branch row
is a coin flip on every contract, an honest policy knob is the right shape and a predictor is not.

This is a change to the live confirmation machine on three products, so red-first and a mutation pass
are mandatory, and it makes DRIFT *stickier*, which is the direction that needs flagging before it
ships.

**What would justify C for the branch later.** The forward measure here is flow. A price-based
outcome (does price continue in the DRIFT direction over the next k buckets) is the measure that
would actually settle it, and it needs a join to `minute_bars`, which carries its own contamination
rules (the `source` column, and the contract roll). It also needs more sessions: at 6 to 13, nothing
under a 30-point margin is readable, and T5's re-opened seeder gap is what limits how fast sessions
accumulate.

## The naming question: keep `signed_pressure_short`

Recommendation is **do not rename**, for three reasons.

1. **The blast radius is large and entirely cosmetic.** `signed_pressure_short` appears in
   `frontend/contract/ws_contract.json` (2 event schemas and 2 table lists), `frontend/src/types/
   events.ts`, `websocket/serializers.py`, `websocket/history_api.py`, `telegram/formatters.py`,
   `core/models.py`, the SVI tracker and types, about 40 test call sites, and **57 occurrences across
   7 prompt skills** (`skills/{es,gc,nq}/trader_expert.md`, the three `market_macro.md`, and
   `skills/specialists/svi.md`). It also appears in `alembic/versions/0004` and `0013`, which must
   not be touched: the migration chain is how the live Timescale volume is rebuilt. A rename means a
   new migration plus a wire-contract field rename that the frontend reads by name.
2. **The name is still accurate and still contrastive.** `short_window: 10` is a live config knob in
   all four templates. `signed_pressure_short` names exactly "mean signed imbalance over
   `short_window`". If `long` is demoted to telemetry rather than deleted, the contrast survives in
   the data model anyway.
3. **The human-facing surface already drops the qualifier.** `telegram/formatters.py:455` prints the
   alert field as **"Signed pressure"**, not "Signed pressure short". The readability concern is
   already solved at the only place a person reads it. The snapshot at `:475-476` keeps both labels
   because it prints both values, which is correct.

## Consumer sites: what belongs in this session and what does not

- **`tracker.py:330`** blocks on the branch decision above. It is the whole of the ruling that this
  pass reopened.
- **`trigger.py:127,130`** reads `signed_pressure_long` against the product-blind
  `_SVI_PRESSURE_EXTREME_THRESHOLD = 0.25` (`:33`). Confirmed inert. Note that repointing it is a
  behaviour change from "never fires" to "sometimes fires" on a live trigger path, so it is not the
  free cleanup it looks like.
- **Display and wire surfaces** (`serializers.py:166,193`, `history_api.py:254,277`,
  `formatters.py:475-476`, `prompt_builder.py:1173`) must move in the **same commit** as whatever
  decision path changes, or the frontend renders a field nothing computes. They are not independently
  actionable.

None of the three should be edited before the branch decision is re-ruled.

## Probe conditions, because they shaped how this was run

The Docker daemon was returning intermittent `500 Internal Server Error` on the Linux engine's
`containers/<id>/json` endpoint throughout. The main pass landed on **attempt 6 of 10**; the
un-confounded re-run landed on attempt 1. Host memory was 13.6% free at 12:16Z and 20.2% at 12:23Z,
which is the documented Windows memory-pressure wedge.

**Two probe readings were wrong because of it and are corrected here.** `docker ps` reported
timescaledb, nats and rithmic-bridge as `(unhealthy)` while `docker inspect` on the same containers
reported timescaledb and nats `healthy`. The rithmic-bridge healthcheck log shows `exit=-1` at
12:15:41, 12:17:13 and 12:20:19, which means the daemon could not spawn the probe, not that the probe
failed.

**The control says the product is fine.** At 12:37:33Z, `max(ts)` on `trades` was 12:37:32Z, one
second old, with **4,064 trades in the preceding 5 minutes**, and `max(timestamp)` on `svi_metrics`
was 86 seconds old (buckets close on volume, so that is a normal gap). The data plane is healthy and
the bridge is demonstrably delivering. This is a control-plane and observability problem, not an
outage, and it should not be filed as one.

**Not actioned, and it is the operator's call.** The documented recovery is `wsl --shutdown` followed
by restarting caddy, which takes the entire live stack down. Nothing was run. What it costs to leave
alone is that every container probe from either session needs retries and any `docker logs` reading
is unreliable while it lasts.
