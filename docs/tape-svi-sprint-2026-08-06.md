# Tape deficit, SVI suite and the carried-over decision list

**Opened 2026-08-06.** Consolidates one session's work across three investigations plus everything
carried forward from before a context compaction. **Nothing in here has been patched.** Every item is
a finding or a decision, per the standing no-autonomous-bug-fixes rule.

This does **not** supersede `docs/work-inventory.md`. It is one bounded surface, in the same pattern as
`docs/signal-lab-research-sprint.md` and `docs/work-inventory-ui-2026-07-26.md`.

**Decision numbering** continues the inventory's log at **D169**. Item IDs use a **`T`** namespace
rather than the `#nnn` sequence, because a concurrent session shares this working tree and extends that
sequence independently.

---

## ⚠ READ FIRST: T1 is ANSWERED. The deficit is REAL, and it now has a mechanism and a split

**Measured 2026-08-13, read-only against production, over the 7 days to 2026-08-12 22:30Z.** The
opening finding stands in magnitude. What was missing was *where* the volume goes, and that is now
decomposed into three terms that need three different responses.

### The reconciliation

Bars label by **end** of interval: a bar stamped 12:35:00 covers 12:34:00 to 12:35:00
(`feeds/bars/feed.py:3-6`), so tick minute `m` must be tested against bar `m+1`. Full outer join on
the corrected alignment, so bar-only, tick-only and shared minutes are all counted rather than only
the ones that happen to overlap:

| Product | shared min | exact match | bar-only min | **bar-only volume** | **partial shortfall** | tick-only min | captured |
|---|---|---|---|---|---|---|---|
| ESU6 | 4,686 | 4,032 (86.0%) | 2,178 | 2,337,618 (**46.6%**) | 634,462 (**12.6%**) | 35 | **40.8%** |
| GCZ6 | 4,669 | 3,765 (80.6%) | 2,216 | 238,723 (**34.8%**) | 52,682 (**7.7%**) | 6 | **57.5%** |
| NQU6 | 4,694 | 4,037 (86.0%) | 2,172 | 1,000,203 (**43.7%**) | 277,479 (**12.1%**) | 33 | **44.1%** |

**The three terms.** Volume is lost to **whole dark minutes** (34.8% to 46.6%), to **partial loss
inside minutes we did capture** (7.7% to 12.6%), and the remainder arrives intact. Captured share of
40.8% / 57.5% / 44.1% reconciles with the independent naive total (41.2% / 57.6% / 44.4%) to within
rounding, which is the arithmetic check on the decomposition.

**`partial_excess` is 7, 9 and 14 contracts across the whole week.** Ticks essentially never exceed
the bar, so there is no double counting and the shortfall is one-directional. That is the sanity check
that makes the shortfall column trustworthy.

### Where the feed is healthy, the tape is EXACT, and that is what localises the defect

On a clean 3h45m window (2026-08-12 18:45Z to 22:30Z) the agreement is perfect: **462 of 462 minutes
equal to the contract** (ESU6 149/149 at 180,218; GCZ6 164/164 at 5,623; NQU6 149/149 at 63,328). The
alignment sweep proves the match is real rather than coincidental: mean absolute per-minute error is
**0.00%** at offset -1 against **53% to 120%** at offsets -2, 0 and +1. Only the documented alignment
fits.

⚠ **Do not read that as "the tape loses nothing".** It was one healthy window; over the full week only
80.6% to 86.0% of *shared* minutes match exactly. What it establishes is narrower and more useful:
**there is no systematic per-tick loss**. When the pipeline is up it reproduces Rithmic's own
aggregation exactly, so the loss is episodic (outages and their edges), not a constant rate. That is
what tells you to fix uptime rather than hunt a decode bug.

**The two producers are independent**, which is what makes this a cross-validation rather than a
tautology. `LiveBarClient.cs:17-25` is a **second HISTORY_PLANT login**, explicitly separate from the
TICKER_PLANT connection "whose MessageRouter has no 201/250 cases", forwarding every received
`TimeBar` (template 250) with "the bridge does no close detection here". The bar volume is computed by
**Rithmic**, not by our code. ⚠ One limit on this, raised in adversarial review and worth keeping:
`minute_bars` has PK `(timestamp, instrument)` and upserts overwrite `source`, so the table is **not**
a retained dual-source record. Do not split results by `source` and read it as two preserved tapes.

### The rider that matters most for calibration: the loss is biased toward the busy minutes

| Product | source | ticked min | dark min | vol/ticked min | vol/dark min | **dark / ticked** |
|---|---|---|---|---|---|---|
| ESU6 | live | 4,075 | 1,521 | 428 | 994 | **2.32** |
| NQU6 | live | 3,522 | 1,674 | 245 | 487 | **1.99** |
| GCZ6 | live | 3,541 | 1,513 | 91 | 116 | **1.27** |

Dark minutes carry **1.27x to 2.32x** the volume of captured ones, so outages preferentially miss the
**busiest** minutes and every percentile or floor derived from observed tick minutes **understates the
upper tail**. This is the direct answer to the question T7 was gated on: the sample is **biased**, not
merely smaller. A plausible mechanism, not yet tested: high volume drives the load that causes the
outage, which would make the bias self-reinforcing.

### What killed the earlier bridge hypothesis, and what the frame ledger says now

`0fe47fe` (2026-08-12) already established that **the bridge is not the cause**: the eight exits close
exactly, `decode_error`, `unhandled_template`, `nats_dropped_ticks` and `nats_publish_errors` are all
0, and the 27.7% acceptance rate was an artifact of the GC option chain pooling into
`trade_frames_received`. This session's counters agree and are explained by it: over 3h53m,
`trade_frames_received` 344,700 = `trade_count` 191,726 + `trade_dropped_presence` 104,389 +
`trade_dropped_flagged_no_data` 32,119 + a residual of 16,466. The other four drop counters are
**exactly 0**, so drops are never partial reads. The 32,119 are chain snapshots of untraded strikes
returning price 0 and size 0, exactly as `0fe47fe` measured over 1,392 intervals. ⚠ The counter
carries no instrument attribution, so this rests on `0fe47fe`'s evidence rather than on this window.

### Two things this does NOT establish, stated so they are not over-read

1. **This is the TRADE tape only.** The book tape is lossy in the same window: queue-overflow drops
   were **mbp 50,625, mbo 39,194, bbo 18,020 against trade 742**. **T18 is not answered by this.**
2. **The bar-only minutes are localised to the persisted-tick pipeline, not specifically to
   TICKER_PLANT downtime.** Bridge, NATS, recorder and DB all sit between. Attributing them is T2/T4's
   job, and the 12.6% partial shortfall is the sharper lead, because it happens while the feed is up.

---

## Part 1: Carried over from before the compaction, VERBATIM

Reproduced from the session transcript rather than from a summary, at the operator's request. Bold
marks the recommendation as it was originally written.

### Operator ruling, 2026-08-06

> "for A, B, C above ive read the questions and options, your recommendations are sound - I'll go with
> those."

**A, B and C are RULED: take the bolded option in each row.** **D was not named and remained OPEN**
until 2026-08-12, when it was ruled as T14 and recorded as D187. That gap was deliberate and was
carried as **T14** rather than assumed either way. See the D section below.

**A2, A3 and A4 are now first-class work items** in `docs/work-inventory.md`'s Phase 10 table
(operator, 2026-08-11; D186). Each carries its own code sites, effort and sequencing there, and all
three are verified unapplied as of that date. They are tracked separately rather than as one piece
because their blast radii differ and because A2 was being mistaken for a producer-side change it is
not: A2 edits two lines of `_select_regime`, while the superficially similar candidate in
`tasks/mech-input-path-diagnosis-2026-08-11.md` rewrites `fuse_flow_vote`'s "all present legs must
agree" invariant, which is **not** ruled by anything on this page. A1, A5, B1, B3, C1 and C3 remain
ruled here and unpromoted.

**A2 was HELD on 2026-08-12 (D188); the measurement was taken the same day and A2 is now CLOSED
INEFFECTIVE (D191).** The hold was right and its stated reason was wrong in the opposite direction.
It said A2's two lines sit downstream of a gate that rarely opens, so the population might be near
zero. Measured over 1,095 directive rows, the gate opens **52.88 %** of the time: `_select_regime` is
reached on 579 of them. What actually blocks continuation is not the gate and not disagreement, it is
a degrade, counted twice. `fuse_flow_vote` returns `WARMING` on exactly `svi is None or svi.degraded`
(`fusion.py:219`), and `_fstate(svi)` returns `None` on exactly the same predicate
(`mech_directive.py:363`), so on the 418 WARMING rows the continuation arm fails on `svi_state`
whatever `flow_agreement` says. Relaxing one of two co-declined terms buys nothing.

Narrowing one condition at a time: 555 reached rows landed BALANCE or COILING, 550 carry an agreement
A2 would admit, **80** also carry a directional dominant and are INCONCLUSIVE rather than WARMING,
and **7** also carry an `svi_state` matching that dominant. Seven cycles in 1,095, and still an upper
bound. On those 80 rows SVI reads NEUTRAL on 68, which is not a continuation state. Separately,
`INTERNAL_DISAGREE`, the one value A2 would keep excluding, occurred **4 times** in the whole span and
R4 caught all four before `_select_regime`, so the predicate A2 installs is true on every row it could
ever evaluate: on this tape A2 does not lower a bar, it deletes a term. **The lever is the degrade
rate** (SVI degraded on 801 of 1,245 finding rows), which is where T11, T7 and A3 already point.
Reproduce with `scripts/probe_a2_reachability.sql` and `scripts/probe_a2_reachability_2.sql`.

### A. Specialists and the directive

| # | Decision | Options |
|---|---|---|
| A1 | Can a confirmed price trend produce a directional bias? | (a) **Add a continuation door on price trend agreeing with the dominant side** (b) leave it veto-only (c) use it only when SVI is degraded |
| A2 | Keep `COHERENT` required for continuation (2.9% of cycles)? | (a) keep (b) **lower the bar to "not INTERNAL_DISAGREE"** (c) keep, but only when SVI is healthy |
| A3 | `_fstate` erases every degraded finding, and SVI is degraded 48% of cycles | (a) keep erasing (b) contribute at reduced weight (c) ~~**let SVI alone pass through in a degraded-but-usable state**~~ 🔴 **(c) IS NOT IMPLEMENTABLE, measured 2026-08-13 (D209): there is no degraded-but-usable state.** All 204 degraded svi findings over 7 days carry `state='NEUTRAL'`, which is `DEFER_STATE['svi']` (`contract.py:114`), and 115 non-degraded findings carry the same string as a real tracker read, so passing it through manufactures a read instead of recovering one. **(b) is blocked by the same fact** and for the same reason: there is nothing to contribute at any weight. `warmup` (114) is `WARMING_UP`, which has no `_SVI_BIAS` entry at all; `stale_clock` (90) has a real label but `classify_svi` defers at `mech_dimensions.py:246-248` before reading it at `:250`, so it never enters the Finding. **Two of the three options were ruled against a data fact nobody had measured.** The live choice is now (a), or a new **(d) make the state distinguishable first** (a non-colliding DEFER state, or carry the tracker label in its own field), which is a prerequisite for (b) and (c) rather than an alternative. Detail and the emission ceiling are on the `work-inventory.md` row. |
| A4 | `volume_profile` is a declared stub with no non-DEFER path | (a) implement developing VA (b) **drop it from the six and re-weight** (c) keep it but stop counting it in `dimensions_aligned` |
| A5 | Brief cadence (Plan 3, never built) | (a) build change-triggered briefs (b) keep hourly (c) **hourly floor plus an event trigger on regime transitions** |

### B. Regime ladder

| # | Decision | Options |
|---|---|---|
| B1 | The anchors themselves | (a) keep tapered p85@5m (b) **lower the short-window anchors so the chip carries information** (c) keep the design but re-seed so each product actually hits it. ES/NQ RTH numbers are already informative, so this is mostly a GC decision |
| B2 | GC re-seed, given GCZ6 has 3.3 days | (a) **wait for 14 days, which is the script's own lock rule** (b) re-seed now off the short sample (c) re-seed off GCQ6 and accept the contract shift |
| B3 | `calibrate_regime_cdf.py` cannot validate ES/NQ | (a) leave as a documented gap (b) **apply the template and drop the GC gate**, which is a small change |

### C. Axis R

| # | Decision | Options |
|---|---|---|
| C1 | `AXIS_R_FLOORS` is flat across products | (a) per-product constants from the p90 tables (b) **derive from a rolling percentile of each product's own delta**, self-maintaining across rolls (c) leave flat |
| C2 | `RETURNS_FLOOR = 2.0` points, same problem | Same three options; it should follow whatever C1 picks |
| C3 | Calibrate on RTH or pooled? | (a) **RTH**, since that is when you read the panel (b) pooled (c) separate floors per session |

### D. Infrastructure (RULED 2026-08-12, D187)

| # | Decision | Options |
|---|---|---|
| D1 | Watchdog missed a flapping engine (needs 3 consecutive failures) | (a) count failures within a window instead of consecutively (b) shorten the probe interval (c) **leave it** |
| D2 | Scheduled task returning `0xC000013A` | (a) **diagnose it** (b) leave it, since hand-runs work |
| D3 | NQ MARKET CLOSED | (a) let me check the socket in your browser (b) give the badge a backend market-phase source of truth instead of inferring from frame arrival (c) fix the `unauthorized` no-retry terminal state |

**Bold now marks the ruling, not the original recommendation.** D1 moved from (a) to (c) and D3 has no
bolded option at all, because measurement changed both. The full reasoning is D187 in
`docs/work-inventory.md`; the short form:

- **D1 leave it.** Option (a) targets a flapping engine, one that passes a probe and resets the
  consecutive counter. `C:\booksmart-logs\docker-autoheal.jsonl` holds 23 `wedge-detected` records
  and every one is uniform, 22 `timeout,timeout,timeout` and 1 `error,error,error`. Not a single
  mixed string, so the shape (a) is built for has never appeared. A genuine miss writes no record
  and so is invisible here, which is why this is a ruling with a trigger rather than a closure: one
  mixed `probes=` string reopens it, and the script already logs that field.
- **D2 closes NO ACTION** (corrected the same day by D190; the first close proposed a fix and was
  wrong). `schtasks /Query` is readable even though `/Create` is refused, and it reports
  `Last Result: 0`. `0xC000013A` is `STATUS_CONTROL_C_EXIT`, which does match the task's
  `Logon Mode: Interactive only`: an interactive task dies with its console session rather than
  failing on its own. That is where the first close stopped, and it proposed re-registering under
  `/RU SYSTEM /RL HIGHEST`. **The control refutes it.** `Interactive only` is present in the working
  case, across all 21 recoveries, and the state file read 1.9 minutes old with both freshness fields
  current, which is the script's own definition of healthy. It is also deliberate:
  `docker_autoheal.ps1:73-74` says `wsl --shutdown` and starting Docker Desktop both work as the
  logged-in user, and the escalation at `:283` launches the Docker Desktop GUI, which SYSTEM cannot
  do from session 0. The proposed fix would have converted a 21-for-21 mechanism into one that
  shuts nothing down. For an interactive task, dying with the session is the design, and the
  coverage bound is correct because Docker Desktop needs that session too.
- **D3 dissolves.** Option (b) shipped as #112 in `00316e2` on 2026-07-28, nine days before this
  question was written, and option (c) is handled by `reconnectPolicy.ts`. What is left is one line:
  `useMarketState.ts:204` derives `closed` client-side from staleness, `nowSec - ts > 90` against a
  30s killzone cadence, and the backend never sends that label. The NQ badge was reporting a feed
  that stopped arriving. D3 folds into T1/T2/T3.

Original suggested order, verbatim: "D3 and A5 change what you see day to day; C1 and B1 make two
panels informative again; A1 to A4 are the deeper directive work and are best done as one piece."

### Supporting measurements behind A/B/C/D

**Regime ladder**, drift rung rank vs designed anchor (positive means quieter than specified):

| TF | anchor | GC 30d | GC live (GCZ6) | ES | NQ |
|---|---|---|---|---|---|
| 5m | p85 | **+6.3** | +4.8 | +4.5 | +3.2 |
| 15m | p80.7 | **+7.4** | +4.1 | +6.8 | +4.4 |
| 1h | p75.3 | **+7.3** | +2.3 | +5.6 | +1.3 |
| 8h | p67.3 | **+10.9** | +1.0 | +2.0 | +0.1 |

Measured GC 5m BALANCED is 90.8%. NQ is the best calibrated of the three, within about 4 points
everywhere.

**Axis R**, measured `|delta|` exceedance over 30d against the flat floors:

| TF | floor | GCQ6 | GCZ6 | ESU6 | NQU6 |
|---|---|---|---|---|---|
| 5m | 150 | 4.96% | 10.5% | 31.9% | 19.2% |
| 30m | 300 | 7.68% | 21.8% | 39.9% | 27.2% |
| 1h | 400 | 9.13% | 19.1% | 41.9% | 30.1% |

Seven of seven cells in the operator's screenshot matched `axisRVerdict` exactly. Axis R is not failing
to compute. The floors demand 150 to 800 contracts and GC delivered 3 to 369.

### Retraction on record

An earlier claim that ES and NQ run a ladder identical to GC's was **wrong, and the fault was the
probe**: `load_template()` only parses, `apply_template()` is what mutates the module dicts, and only
the first was called, so it printed module defaults (which are GC's numbers) three times. Corrected
probe prints moved-window counts of GC 0/9 (its template equals the defaults by design), **ES 9/9,
NQ 9/9**. Each product runs its own ladder.

### Trap recorded during that work

`load_front_month_range` picks one volume-dominant contract for the whole window, so a 30d GC run
silently measured **GCQ6**, whose bars stop 2026-08-03. Shortening to 10d gets GCZ6, but GCZ6 then has
only 4,735 bars (about 3.3 days), so its 12h/24h rows are roughly 3 independent observations and were
not treated as evidence.

---

## Part 2: Chart real-time investigation, carried over

### Ruled out, each with evidence

- **Premise checked:** `frontend/dist` (08-05 09:18) is newer than the newest `frontend/src` file
  (08-04 22:10), so the running bundle matches the source that was read.
- **PRICE_TICK is not trade-gated.** `main.py:5797` publishes every `BBOEvent` to the event bus and
  `serializers.py:112` maps it straight to `PRICE_TICK`, so price rides the full BBO rate.
- **The render path has no throttle.** `scheduler.ts` is a standard rAF-coalesced dirty flag.
  `useChartData.ts` applies ticks straight to the controller, never through React state.
- **The server queue keeps the freshest tick**, dropping oldest under load rather than newest.

### What is actually happening

Bridge tallies for the day:

```
43   rithmic.heartbeat_timeout      (timeout_ms=150000)
43   rithmic.reconnect_triggered
32   rithmic.live_bar_forced_logout
120  rithmic.live_bar_connection_error
```

34 reconnects fell in the last three hours, roughly one every five minutes. **`timeout_ms=150000` means
nothing declares a dead connection dead for 150 seconds.**

Caught live: probes at 15:47 saw 1 to 2 messages in 60 seconds, and the same probe at 15:39 saw 5,758. The
bridge logged `heartbeat_timeout` at 15:48:37.

### Duty cycle, measured

8 minutes in 10 second bins, control heartbeat max 0.079s so the probe itself was healthy:

```
GC   35.4% of wall clock with NO tape
     XX.XX.XXXXXXXX......XXXXX.......................

ES   20.8% of wall clock with NO tape
     ...XX.X..XX.X........XXXX.......................

NQ   16.7% of wall clock with NO tape
     ....X.X..X..X........XXXX.......................
```

The `XXXX` band at bins 21 to 24 is simultaneous across all three products, so that stretch is a shared
upstream outage rather than anything product specific.

**Honest caveat, carried over verbatim in substance:** this is a single 8 minute sample containing one
reconnect. Treat 35/21/17 as evidence of scale, not as a daily average. It lines up with the soak
measurement already on record putting the ES/NQ tick feed at 68 to 74 percent uptime.

### Two distinct causes

**ROOTED: history-plant logins evict the live bar feed.** 867 history-plant logins and 12,607
volume-profile history requests. All 15 sampled forced logouts sit within 0.000 to 0.003 seconds of a
history-plant login. Concentrated in the post-restart backfill window (441 logins across 14:30 to
14:50). Reproduces the known one-session-per-plant signature.

**NOT ROOTED: the `heartbeat_timeout` reconnects on the ticker connection.** These kept firing every
five minutes through 15:48, well after the login storm ended at 14:50. **This is the one that freezes
the chart price**, because PRICE_TICK rides the ticker plant, not the live bar feed. No cause has been
established and none is being guessed at.

### Engine wedged twice, separately

```
08:06:25Z  wedge-detected  probes="timeout,timeout,timeout"  downSeconds=192
08:07:30Z  recovered       totalSeconds=60
14:31:31Z  wedge-detected  probes="timeout,timeout,timeout"  downSeconds=338
14:32:40Z  recovered       totalSeconds=58
```

Auto-heal worked correctly, but `wsl --shutdown` drops all eight containers for about 60 seconds, and
each recovery triggers a fresh backfill, which triggers the login storm above.

### Three questions still open from that investigation

1. Keep digging on the unrooted ticker-plant `heartbeat_timeout` cycle, or pause? (**T2**)
2. Change the 150 second detection window independently of root cause? It converts every drop into a
   multi-minute freeze regardless of why the drop happened, and it is the single highest-leverage
   change available. (**T3**)
3. The backfill login storm is self-inflicted and coupled to restarts: 441 history-plant logins in 20
   minutes after the 14:32 restart, each capable of evicting the live bar session. Worth treating as
   its own item, since every future restart re-triggers it. (**T4**)

---

## Part 3: SVI suite investigation, NEW this session

Three operator symptoms, each turned into a number.

### (c) Pressure EMA is not low, it is never computed

**`signed_pressure_ema` is NULL on 100.0% of all 1,503 buckets across all three products over 7 days.**

`SVIConfig.ema_enabled` defaults to `False` (`indicators/svi/config.py:31`), and `_close_bucket` takes
the else branch and assigns `self._ema = None` (`indicators/svi/tracker.py:163-167`). **No template
sets `ema_enabled`**: `gc-default`, `es-default`, `es-draft`, `nq-default` and `nq-draft` all set only
`bucket_volume`, `short_window`, `long_window`, `warm_up_buckets`, `directional_min_buckets` and
`divergence_min_price_move`.

The panel is faithfully rendering a null. There is no signal to be low. → **T8**

### (b) Long and short track each other because they are the same series averaged twice

Both come from `_signed_pressure()` (`tracker.py:409-413`), a plain trailing mean: short is the last 10
buckets, long is the last 50. The 10 are inside the 50. That nesting alone forces a correlation of
sqrt(10/50) = **0.447** under independence, before any market behaviour.

| | corr(short, long) | construction floor | sd(short) | sd(long) |
|---|---|---|---|---|
| GC | 0.473 | 0.447 | 0.0527 | 0.0283 |
| ES | 0.634 | 0.447 | 0.0402 | 0.0278 |
| NQ | 0.646 | 0.447 | 0.0382 | 0.0241 |

GC sits 0.026 above the arithmetic floor, so on gold there is almost no shared signal beyond the
overlap itself. Both series live within roughly plus or minus 0.05 because averaging shrinks dispersion
by sqrt(n), so displayed to two or three decimals they cannot help but look like the same small number.

This is arithmetic, not a defect. It does mean the long window contributes very little. → **T10**

### (a) The degrade rate, reconstructed exactly

The gate is `coverage_complete = warmup_complete AND clock_healthy` where
`warmup_complete = buckets_completed >= 20` (`ai/context_engine.py:571`, a **hard literal**) and
`clock_healthy = bucket_dur <= 1800 AND age <= 1800` (`context_engine.py:609`).

Reconstructed over a clean 48h window with infrastructure outages excluded:

| | degraded | warm-up `bc<20` | stale `dur>1800` | stale `age>1800` |
|---|---|---|---|---|
| GC | 27.1% | 11.4% | 9.3% | 6.4% |
| NQ | 41.4% | **37.0%** | 1.2% | 3.2% |
| ES | 46.0% | **22.8%** | 12.1% | 11.1% |

**The warm-up arm dominates on all three.** This refines the "48% of cycles" figure quoted in A3.

### Why warm-up dominates

The gate wants 20 closed buckets. At the tape actually received that takes **4.6h (NQ), 4.9h (GC),
6.3h (ES)**. There were four restarts on 08-06 alone (05:23, 08:07, 13:00, 14:48), so the interval
between restarts is routinely shorter than the warm-up itself.

The seed exists to cover exactly this, but its yield is arithmetic: replayed contracts divided by
`bucket_volume`.

| Restart (UTC) | GC | ES | NQ |
|---|---|---|---|
| 08-06 05:23 | 0 buckets, **0 trades** | 0 buckets, **0 trades** | 0 buckets, **0 trades** |
| 08-06 08:07 | 0 buckets, **0 trades** | 0 buckets, **0 trades** | 0 buckets, **0 trades** |
| 08-06 13:00 | 24 from 10,294 | **5** from 20,379 | **12** from 17,780 |
| 08-06 14:48 | 39 from 16,430 | 22 from 74,798 | 34 from 48,396 |

20,379 / 4,000 = 5.1 on ES. 17,780 / 1,500 = 11.9 on NQ. Both land under the 20 gate. Two seeds
returned 0 trades outright. → **T5**, **T6**

`bucket_volume` is calibrated in the templates as "0.43% of ADV, measured", against **exchange** ADV.
Against the tape actually received it is roughly 3.5x too large. Design intent was a 1.3 to 1.6h
warm-up. Reality is 4.6 to 6.3h. → **T7**

### The TRENDING regimes are unreachable

`regime_pressure_threshold = 0.13` now sits beyond p95 of `|signed_pressure_short|` on every product
(GC 0.110, ES 0.085, NQ 0.076). Rows clearing it: GC 1.5%, ES 0.5%, NQ 0.3%.

**TRENDING_LONG and TRENDING_SHORT fired zero times in 1,503 buckets across all three products over 7
days.** Two of the eight regimes are dead in practice.

The `SVIConfig` docstring still claims that gate "sits near p95 of |signed_pressure_short|", which was
true of a 1,072-bucket GC sample in 2026-06 and is not true now. → **T9**

> ⚠️ **Corrected 2026-08-13 when T9 re-measured it (`57e20c7`). The heading above overstates and the
> p95 figures do not reproduce.** Over 7 days of `svi_metrics`, p95 of `|signed_pressure_short|` is
> **GC 0.1316 (n=698), ES 0.0647 (n=353), NQ 0.0753 (n=553)**. So 0.13 sits **at** GC's p95, which is
> where the docstring says it should sit; that clause was true of gold and stale for ES and NQ. It sat
> beyond **ES's p99 (0.1059)** and between **NQ's p95 and p99 (0.1412)**. And TRENDING is not dead
> everywhere: `flow_regime` carries **3 TRENDING_LONG rows on GC** in the window, so the table below
> reads 0% at one decimal place rather than zero occurrences. The defect the row named was real but
> misattributed: the gate was not miscalibrated, it was **shared**, because `SVITemplate` carried no key
> for it. ES now takes 0.065 and NQ 0.075; **gold is unchanged**.

Observed regime distribution over 7 days:

| Regime | ES | GC | NQ |
|---|---|---|---|
| NEUTRAL | 73.4% | 51.9% | 65.9% |
| DRIFT_LONG | 12.9% | 5.9% | 5.6% |
| DRIFT_SHORT | 4.0% | 28.0% | 7.8% |
| CHOPPY | 6.2% | 0.3% | 17.3% |
| ABSORBING | 0% | 11.5% | 0% |
| WARMING_UP | 3.5% | 2.4% | 3.4% |
| TRENDING_LONG | **0%** | **0%** | **0%** |
| TRENDING_SHORT | **0%** | **0%** | **0%** |

### Operator hypothesis: confirmed, with one correction

The operator proposed mid-investigation: "perhaps our thresholds (buckets for divergence/lag, volume
per bucket etc.) are too high for the SVI measures?"

**Confirmed** for `bucket_volume` (T7) and, additionally, for `regime_pressure_threshold` (T9), which
was not named.

> ⚠️ **Both halves of that confirmation were later refuted, on their own measurements.** T7 closed
> DO-NOT-RECALIBRATE: warm-up is 1.03x to 1.6x over intent, not 3.5x, so `bucket_volume` is not too
> high. T9 is narrower than "too high": the threshold was correct for the product it was fitted to
> and too high for the two that inherited it. The operator's hypothesis holds for **ES and NQ only**,
> and the mechanism is a missing per-product key rather than a stale number.

**Not confirmed** for the divergence and lag gates that were named: ABSORBING fires on 11.5% of GC
buckets, CHOPPY on 17.3% of NQ and 6.2% of ES. Those gates are alive and working.

### Design concerns worth a ruling

- **Recalibrating `bucket_volume` to received volume assumes the ~28% we receive is a representative
  sample.** If large prints or a particular venue are systematically missing, signed imbalance is
  **biased, not merely noisy**, and a smaller bucket makes a biased number more responsive rather than
  more correct. This is the reason T1 gates T7.
- **The tracker already has graduated availability.** `directional_min_buckets = 5` lets it publish
  DRIFT and NEUTRAL at 5 buckets, but the specialist gate ignores that tier and demands 20, discarding
  the design at the last step. → **T11**
- **The 20 is duplicated.** `context_engine.py:571` holds a literal while the tracker reads
  `warm_up_buckets` from config, so two independent values must be kept in agreement by hand. → **T11**

---

## Part 4: Stale `for_gold()` references

Operator flagged this explicitly as important.

`SVIConfig.for_gold()` **does not exist.** `indicators/svi/config.py` is 108 lines and defines no such
classmethod. Per-product configuration now flows through `load_svi_config(template)`
(`config.py:809-818`) reading the `svi:` section of the product's analysis template.

Three places still assert otherwise:

| Location | Text | Problem |
|---|---|---|
| `config/templates/gc-default.yaml:30` | `svi:  # SVIConfig.for_gold()  (svi/config.py:110)` | Cites a method and a line number that do not exist; the file has 108 lines |
| `src/booksmart/ai/prompt_builder.py:174` | `"svi_dmin_note": "= 5 on GC, the for_gold() config"` | Ships into the **LLM prompt**, so a model is being told about a config path that does not exist |
| `AGENTS.md` | "Five of them carry gold-tuned `for_gold()` classmethods ... `liquidity` ..., `svi`, `delta`, `absorption`, `buysell_program`" | Lists SVI as carrying `for_gold()` |

`prompt_builder.py:174` is the one with live consequences, since it reaches model input rather than
just a reader. **The other four `for_gold()` claims in AGENTS.md have NOT been verified** and should be
checked in the same pass rather than assumed correct or assumed wrong. → **T12**

---

## Part 5: the ORDER BOOK / COB card, investigated 2026-08-06

Operator report: the stacking and pulling rows "are meant to be displayed but arent always (rarely are
actually)", and the header badge "mostly says UNKNOWN". Two symptoms, **two different causes**. Neither
is a display bug and neither is a producer failure.

### The card's actual contract

Only four elements, from `CobModule.tsx`: the regime badge, the depth bar with BID/ASK totals, up to
**four** marker rows (`MARKERS_CAP = 4`), and the NEAR-BBO gauge. Nothing structural is missing when it
looks sparse. Worth knowing: the `COB_SNAPSHOT` payload also carries `bins`, `blocks` and
`block_min_size`, which this card ignores entirely and only the chart's COB gear consumes.

### Symptom 1: the marker rows. The data exists, the card cannot see it.

Production is healthy and continuous. `liquidity_dynamics` holds 46,158 rows all-time, newest minutes
before the probe ran. Last 24h:

| | STACKING/hr | PULLING/hr | total/hr |
|---|---|---|---|
| GCZ6 | 19.33 | 15.25 | **34.6** |
| NQU6 | 7.54 | 5.83 | 13.4 |
| ESU6 | 4.54 | 2.75 | 7.3 |

**Cause:** `useFlowLive.ts:148` initialises `markers` to `[]` and fills it only from a live
`LIQUIDITY_MARKER` subscription (`:214-217`). There is **no history seed**, although the same hook does
seed SVI from history (`:237`, `domain: 'svi'`). So it is an omission, not a design stance.

The backend already serves exactly what is needed: `normalize_liquidity_marker_history`
(`history_api.py:351`) maps stored rows into the live `LIQUIDITY_MARKER` field names. **The capability
is built and this card does not use it.** The chart overlays (`stackPull.ts`, `hydrate.ts`) do hydrate,
which is why stack/pull works elsewhere in the product.

This matters because arrival is **bursty**. Median gap 0.0s, but:

| | mean gap | max gap |
|---|---|---|
| ESU6 | 483.9s | **43,000.9s (11.9h)** |
| NQU6 | 268.0s | 16,912.0s (4.7h) |
| GCZ6 | 103.8s | 15,496.8s (4.3h) |

Any page load inside a gap shows nothing until the next burst. And `CobModule.tsx:87` gates the whole
block on `markers.length > 0`, so it vanishes rather than showing an empty state, which is why the card
reads as structurally different rather than merely quiet. → **T17**

### Symptom 2: `UNKNOWN 0.00` is a real backend state, not a fallback

The frontend's own fallback for a missing regime is `—` (`CobModule.tsx:20`), so the wire genuinely
carries the string `UNKNOWN` and the number `0.0`.

The classifier at `dynamics.py:453-473` is **exhaustive**: every branch assigns a regime, and `:475`
floors confidence at 0.1. No branch can produce `UNKNOWN`, and `0.00` is unreachable once it runs. So
the badge means the evaluator returned early at `dynamics.py:413`:

```python
min_required = self.config.trend_shift_lookback_frames // 4   # 12000 // 4 = 3000
if n < min_required:
    return
```

**Confirmed exactly, no exceptions:** all 45 recoveries from UNKNOWN in 48h landed at `sample_count`
**3000 to 3040**, `window_fill_pct` **0.2507 to 0.2514**. A reset clears that buffer (`:538`) and sets
the badge back to UNKNOWN (`:539`).

Measured frame cadence, against the config comment claiming a 100ms cadence:

| | frames/sec | warm-up to 3000 |
|---|---|---|
| ESU6 | ~~10.43~~ | ~~4.8 min (on design)~~ |
| NQU6 | 5.62 | 8.9 min |
| GCZ6 | **2.95** | **17.0 min** |

🔴 **The ES row is IMPOSSIBLE and is withdrawn (2026-08-13, D213).** `heatmap.py:175` returns early while `now_mono - _last_capture_mono < _frame_interval_s`, and `_frame_interval_s = frame_interval_ms / 1000` with `frame_interval_ms: int = 100` (`indicators/liquidity/config.py:19`, not a template field, in no yaml, no env override). **Capture is hard-capped at 10.0 frames/s**, so 10.43 cannot be a book-frame rate, and the 4.8 min derived from it sits below the 5.00 min physical floor for 3000 frames at the cap. Reading it as "on design" inverted the check: a number *above* the cap is evidence the measurement is not of this quantity, not evidence the design is met.

**Measured directly instead**, restart to first regime row, 25-26 clean observations per product:

| | median warm-up | mean | implied frames/sec |
|---|---|---|---|
| NQU6 | **10.2 min** | 12.3 | 4.90 |
| ESU6 | **13.7 min** | 18.1 | 3.64 |
| GCZ6 | **16.5 min** | 20.3 | 3.03 |

The cadence model is validated on NQ (within 15 %) and GC (within 3 %); its single failure was that one input. Refills span **1.6x**, not the 3.5x this table implied, and they are ordered exactly as cadence predicts.

Recoveries from UNKNOWN in 48h: ES 18, GC 12, NQ 15. Containers restarted **five** times on 08-06. → **T18**

### The control, which refuted the simple story

All three trackers were warm at the moment of checking: GC `BREAKOUT_IMMINENT 1.00`, ES `UPTREND 0.94`,
NQ `UPTREND 1.00`, all at 17:38Z. **The badge is not permanently stuck**, and the operator's screenshots
were taken inside a warm-up window. Without this control the finding would have been written up as
"the regime evaluator is broken", which is false.

### Not established, and deliberately not guessed

- **What share of the day the badge actually reads UNKNOWN.** A reset writes no row, so "time before
  recovery" (mean GC 9,425s / ES 6,056s / NQ 6,870s) cannot be decomposed into time-holding-a-regime
  versus time-in-UNKNOWN. It is an upper bound only. Closing this needs a reset log line or a periodic
  sampler.
- **Why GC's book cadence is 2.95/s against a designed 10/s.** It resembles the T1 tape deficit but
  that is a hypothesis, not a finding.

### Predictions that were wrong

- Predicted >30% of regime transitions would originate from UNKNOWN. Measured **ES 18.8 / GC 25.0 /
  NQ 14.6**.
- Predicted warm-up would take hours. Measured **4.8 to 17.0 minutes**.
- Predicted the 12,000-frame window would rarely fill. It reaches 1.0 on **43/96 ES, 25/48 GC, 66/103 NQ**
  transitions.
- Predicted marker production above 10/hour on every product. ES is **7.3**.

---

## Execution order

~~**T1 gates T5 through T11.**~~ ✅ **T1 is CLOSED (2026-08-13, D193). The gate is lifted, but it does
not open cleanly**, and the difference decides how T5 to T11 are built. There is **no systematic
per-tick loss**, so nothing needs re-deriving merely because the numbers were wrong; where the
pipeline is up it reproduces Rithmic's own aggregation exactly. But the tape is still **missing 42% to
59% of volume** to outages and their edges, and the missing part is **biased toward the busy minutes**
(1.27x to 2.32x). **Calibrate against `minute_bars`, which is complete, wherever the quantity exists
there, and correct for the bias where it does not.**

⚠️ **That instruction has a limit, and T7 is where it bites.** It applies to calibrating a *number*,
not to substituting a *source*. A threshold is only comparable to `minute_bars` if the consumer reads
market-wide volume; where the consumer reads the received tape directly, as SVI's bucket trigger does
at `tracker.py:133`, `minute_bars` cannot be put into it and the bias is a statement about what the
observed bucket represents, not about what the threshold should be. State the target in the unit the
consumer consumes before quoting a complete-market figure at it. See D197.

⚠️ **`docs/work-inventory.md` owns the status of every `T` item, and this document's status
column is derived from it.** The two registers had diverged in both directions by 2026-08-13, and a
priority list built from this file alone put three already-finished items (T5, T11, T13) back on the
work list while hiding `T19`, which is the one row marked 🔴. This file keeps the narrative and the
measurements; when the two disagree, work-inventory wins and this file gets corrected. See D196.

### Gate: characterise the tape before tuning to it

| ID | Item | Note | Effort |
|---|---|---|---|
| ~~**T1**~~ | ~~**Establish where 70% of the tick tape is lost**~~ | ✅ **CLOSED 2026-08-13 (D193). The deficit is REAL and now decomposed; see the READ FIRST section.** Captured share is **40.8% / 57.5% / 44.1%** (ESU6 / GCZ6 / NQU6), reconciling with the independent naive total to within rounding. It splits into **whole dark minutes 34.8% to 46.6%**, **partial loss inside captured minutes 7.7% to 12.6%**, and the rest intact. ⚠️ **My first reading of this was wrong and is recorded so it is not repeated:** on one clean 3h45m window 462 of 462 minutes matched exactly, and I read that as "the tape loses nothing". Over the full week only 80.6% to 86.0% of *shared* minutes match. Adversarial review caught it; the fix was a full-outer reconciliation instead of an inner join, which is what surfaced the partial-shortfall term the inner join structurally cannot see. What the exact window **does** establish is narrower and still valuable: the loss is **episodic, not a constant rate**, so the work is uptime, not a decode bug. **The DB-writer exclusion stands** (reconfirmed by #156) and **the bridge exclusion stands** (`0fe47fe`). **T2/T4 inherit the item.** | ~~L~~ **Done** |

### Independent of T1, safe to do now

| ID | Item | Note | Effort |
|---|---|---|---|
| ~~**T8**~~ | ~~Enable `ema_enabled`~~ | ✅ **CLOSED 2026-08-13 on verification, no new code. Already shipped as `8308dda` (2026-08-10, "compute the pressure EMA by default") and deployed in `faad4a3`.** ⚠️ **This row's stated mechanism does not exist and that is why it read as open**: there is no "one template line per product". `SVITemplate` has no such field and `_section` raises `TemplateError` on an unknown key, so the queued edit would have failed. It was fixed at the dataclass default instead: `svi/config.py:31` is now `ema_enabled: bool = True`, and `:34` records "``ema_enabled`` was False until T8" in the code itself. The `ema_span >= 2` guard is real and still enforced at `:110-111`. | ~~XS~~ **Done** |
| ~~**T12**~~ | ~~Correct the three stale `for_gold()` references, and verify the other four AGENTS.md claims~~ | ✅ **CLOSED 2026-08-13. The references were already gone; the AGENTS.md sentence describing them was the last stale thing and is now corrected.** `for_gold` returns **zero hits across every file type in `src/`**, not just `.py`. `prompt_builder.py:174` no longer holds a `for_gold` reference at all; it is now `_SPECIALIST_PROSE_TOKENS`, the per-product token table. AGENTS.md still claimed "the only surviving `for_gold` string in `src/` is prose", which was true when written and is not now, so it was replaced with the re-measured statement and dated. **The other four AGENTS.md claims were verified separately and closed as work-inventory #160** (`a8f9c68`), so that half of this row was already discharged. | ~~S~~ **Done** |
| ~~**T3**~~ | ~~Ruling on the 150s heartbeat detection window~~ | ✅ **SHIPPED 2026-08-12 (`69d9d9b`).** The window was not the defect. Liveness is now frame arrival within 1.5x the server-supplied interval, not heartbeat-reply latency, which the protocol never bounded. Faster detection and fewer false positives. Built into the image, not yet deployed. | Done |
| ~~**T17**~~ | ~~**Seed the COB card's marker list from history.** `useFlowLive` starts `markers` at `[]` with no hydrate, while `normalize_liquidity_marker_history` (`history_api.py:351`) already serves exactly the right shape and the same hook already seeds SVI this way.~~ | ✅ **CLOSED 2026-08-13 on verification, no new code. Already shipped as `b7674da` (2026-08-12, "hydrate the COB marker rows from history"), 49 lines of hook and 128 of test.** `useFlowLive.ts:281` now requests `get_history` with `domain: 'liquidity_markers'` at `MARKERS_CAP`, and `:121` merges the seeded rows into whatever the live subscription has already delivered, which the row did not ask for but which the cap makes necessary: the card shows the four **newest** markers, and one live marker is not four, so a naive seed-then-live would shrink the list on the first live arrival. 📌 **Both halves shipped.** The parenthetical second half is done too, and it took the recommended branch: `CobModule.tsx:87-95` keeps the block and renders `EmptyState title="no stacking or pulling yet"`, with the reason in the code, that marker arrival is bursty (max observed gap 11.9h on ES) so an empty list is the normal quiet state and dropping the block made a quiet card read as a structurally different card. | ~~S~~ **Done** |
| ~~**T14**~~ | ~~Rule on D1, D2, D3~~ | ✅ **CLOSED 2026-08-12 (D187).** D1 leave as is, D2 diagnosed and handed to the operator, D3 dissolved into T1/T2/T3. | Done |

### ~~After T1~~ Unblocked by T1 on 2026-08-13, and each inherits the bias it measured

| ID | Item | Note | Effort |
|---|---|---|---|
| ~~**T7**~~ | ~~Recalibrate `bucket_volume` to received volume~~ | ⛔ **CLOSED DO-NOT-RECALIBRATE 2026-08-12 in `work-inventory.md` (`3167df8`); the premise is refuted by measurement.** Warm-up measured from every visible tracker reset over 14 days is ES 2.13h median, GC 2.12h, NQ 1.65h, not the 4.6 to 6.3h the row claimed. Against a 1.3 to 1.6h intent that is 1.03x to 1.6x over, not 3.5x, so the proposed shrink would land **below** intent and re-base `short_window` and `long_window` onto about a third of the tape they read now. ⚠️ **My 2026-08-13 note reopening this row was WRONG on its premise and is withdrawn. D197 records it.** It said `bucket_volume` is "fitted to received ticks" and recommended deriving the target from `minute_bars`. Both halves fail on a reading of the code: the tracker closes a bucket on **received** volume (`tracker.py:133`, `while self._current_bucket.total_volume >= self.config.bucket_volume`), so a `minute_bars` target cannot be applied to it at all, and the thresholds were never fitted to received ticks in the first place, since the templates record them as **0.43% of exchange ADV, measured** (`es-default.yaml:41`, `nq-default.yaml:41`; GC 500 / ES 4,000 / NQ 1,500). ✅ **What survives, as a rider that does not reopen the row:** `minute_bars` establishes the full-market availability bias (dark minutes carry 1.27x to 2.32x the volume of captured ones), so any future T7 proposal must first state whether it targets **wall-clock responsiveness** or **full-market-volume exposure**, and then translate that target back into the observed-volume trigger the tracker actually consumes. 🔎 **Unmeasured and deliberately not acted on:** a threshold set from exchange ADV while only 41% to 58% of volume is received implies wall-clock warm-up runs long against that intent, which points the same way as the 1.03x to 1.6x above. It is arithmetic, not a measurement, and it is not a reason to reopen. | ~~M~~ **Closed** |
| ~~**T9**~~ | ~~Re-derive `regime_pressure_threshold` from a current sample~~ | ✅ **SHIPPED 2026-08-13 (`57e20c7`), closed in `work-inventory.md`, and it was not the recalibration this row describes.** Both headline numbers were wrong. p95 of `|signed_pressure_short|` over 7 days is **GC 0.1316 (n=698), ES 0.0647 (n=353), NQ 0.0753 (n=553)**, so 0.13 sits **at** GC's p95 and gold needed no change at all; and TRENDING was not at zero occurrences, `flow_regime` carries 3 TRENDING_LONG rows on GC. 🔎 **The defect was that one number served three products:** `SVITemplate` carried no key for the field, so ES and NQ inherited the gold default with no override path, and it sat beyond ES's p99 (0.1059) and between NQ's p95 and p99 (0.1412). **ES takes 0.065, NQ 0.075, gold is untouched.** The docstring is rewritten in the same change with the sample behind each figure. ✅ Pressure was the binding conjunct of the three: the SNR conjunct passed 15.8% to 39.4%, so `regime_snr_threshold` was never the gate. 8 guards red first, 6 mutations killed, 5505 passed / 27 skipped, ruff clean. 🔴 **Opened a live deploy hazard** (bind-mounted config ahead of the image): ES and NQ cannot start on `395f2ea` until the rebuild. See `docs/deploy-notes.md`. | ~~S~~ **Done** |
| **T5** | Seed yield lands under the warm-up gate | 🔴 **RE-OPENED 2026-08-13 (D203); the close below was measured once, at the best hour of the day.** 📊 On today's `05:24:18Z` start the `ed7592a` gauges read **ES 2, GC 11, NQ 7** buckets against a gate of 20, the same order as this row's original ES 5 / NQ 12. ✅ **The control exonerates the `cc25aef` hoist that deployed between the two readings:** rows standing in `trades` for the window are GC 5,364 / ES 8,415 / NQ 11,012 against recorded `replay_rows` of 5,364 / 8,415 / 11,003, so the seeder replayed everything present. 🕐 It is the clock: ESU6 carries 12,314 trades in the 05Z hour against 271,675 at 14Z (22x; NQ 11x, GC 2.2x), the close was taken at `19:09Z`, and this row's incidents were at `05:23` and `08:07`. ✅ The mechanism is exact, seeded buckets = floor(replayed volume / `bucket_volume`), so the deficit is arithmetic: **ES cannot reach even `directional_min_buckets = 5` from an overnight seed** (20,000 needed, 9,626 available), matching T16's ES `svi` at 70.0% degraded. ⛔ Surfaced, not patched. Superseded close follows. ~~✅ **DOES NOT REPRODUCE, closed 2026-08-12 in `work-inventory.md` (`3167df8`), measured on a live restart.**~~ ~~ES 5 and NQ 12 buckets against a gate of 20.~~ The 18:42 container recreate gave a free live reading: seed yield is **137, 128 and 153** SVI buckets against a gate of 20, from about 20x the replayed trades this row quotes. That is consistent with T1, where the original number turned out to be a source-blind artifact. 📌 **What replaces it is `T19`, and it is larger**: the tracker is cold for ~27 minutes after every process start, and it is the dominant source of the `warmup` DEFER. | M **Re-opened** |
| ~~**T19**~~ | ✅ **FIXED 2026-08-13 (`cc25aef`), DEPLOYED AND VERIFIED the same day (`395f2ea-dirty`). Neither option below was taken.** It turned out to be #161 seen from the other side: 98.8% to 99.4% of the backfill holding SVI cold was fetched and then discarded by a check that ran after the fetch. Hoisting that check in front of the fetch removes 95.6% to 96.9% of the cold window without reordering startup. 📊 **Measured on the first start of the new image** (containers up 05:24:18Z): the cold window is **44 s on GC, 56 on ES, 36 on NQ**, against 1651 / 1710 / 1652 s. Backfill fell to 6.4 / 16.6 / 11.5 s, `chunks_skipped_live` reads 161 / 164 / 163 and `chunks_fetched` 1 / 3 / 3. `data_coverage` gained no `source=backfill` trade rows, so the speed was not bought by stamping live-owned ranges as repaired. See **D198** and **D200**, and `work-inventory.md` for the full numbers. ~~🔴 **The SVI tracker is cold for ~27 minutes after every process start, and that is the dominant source of the `warmup` DEFER.**~~ Filed 2026-08-12 as T5's replacement; the full row lives in `work-inventory.md`. Measured on the 18:42 recreate: start **18:42:18**, `seed.complete` **19:09:47**. The seeder is fast (9 to 34 s). The window is a **serial** history-replay gap backfill that runs ahead of it, one request per ~9 s covering three days. Until it finishes, `get_current_state` serves the cold branch, `flow_regime` is `WARMING_UP`, `classify_svi` DEFERs, and the mech directive loses a dimension. Over 7 days `warmup` is **114 of 216** degraded SVI findings, spread across every hour including peak RTH, which is what a restart-driven cause looks like and a session-boundary cause does not. | ⛔ **Surfaced, not patched.** Options not yet costed: seed before the gap backfill rather than after it, or run the backfill concurrently. ✅ **Three causes ruled out, worth as much as the cause found:** reconnects do not wipe the warm-up (`svi.on_feed_gap()` at `main.py:5401` is unconditional and retains every closed bucket); the only `reset_session()` callers are the 21:00/22:00 UTC cron and the contract roll; and the degrades do not cluster after that cron. ✅ **The misattribution trap on the way in is FIXED (`dca5b7b`), so it is history and not a live hazard.** `main.py` used to log "Feed reconnected, resetting indicator state" on a path that deliberately does NOT reset SVI, describing pre-#117 behaviour and reading as a confirmed root cause for the symptom it prevents. The line now names what is kept and what is cleared; the old string is gone from `src/`. | ~~M~~ **Done** |
| **T6** | Two seeds returned 0 trades entirely | 05:23 and 08:07 on all three products. Distinct from T5: not underfill, but total absence. Undiagnosed. ✅ **Checked 2026-08-13 and it did not recur; the row stays OPEN and now carries a trap (D203).** `ed7592a` is an ancestor of the deployed `395f2ea`, so the `seed.completed` / `replay_rows` / `svi_buckets` gauges exist from the `05:24:18Z` start; the signature query (`completed = 0 or replay_rows = 0`) returns **0 rows** against GC 5,364 / ES 8,415 / NQ 11,003 replayed. 📌 **One clean start is not evidence of absence for a defect already established as intermittent**, so what this buys is the next occurrence arriving as a metric rather than a log hunt. ⚠️ The same probe re-opened **T5**. | M |
| **T10** | `signed_pressure_long` is a weak statistic | 📊 **RE-MEASURED 2026-08-13 in `work-inventory.md` (D205). ~~sd 0.024 to 0.028 against a neutral threshold of 0.05.~~ Neither number reproduces, and the design claim comes out stronger.** sd(long) is **0.0328 / 0.0512 / 0.0330** and corr(short, long) is **0.802 / 0.704 / 0.843**, far ABOVE the sqrt(10/50) = 0.447 construction floor rather than at it. sd(short)/sd(long) is 1.15 to 1.33 against the 2.24 independent buckets would give, so the long window's nominal 5x data buys **1.32x to 1.77x** effective sample, and when both are directional they agree on sign **98.9% to 100%**. It is a lagged copy of `short`, not a second opinion. 🔴 **One part is defect-shaped and it is on the live trigger path:** `signals/trigger.py:33` hardcodes `_SVI_PRESSURE_EXTREME_THRESHOLD = 0.25` product-blind, which sits **above the 7-day maximum on ES (0.1805) and NQ (0.1653)** and fired 2 of 705 on GC. T9's shape exactly. Surfaced, not patched. 🧭 Four options with tradeoffs are on the row; recommendation is **D now, C as the direction, A behind a red-first test, B refuted by the measurement**. | M |
| **T18** | **COB regime warm-up cost.** The gate needs 3000 book frames (`dynamics.py:412`, `12000 // 4`), which is 4.8 min on ES but **17.0 min on GC** at measured cadence, and it resets to `UNKNOWN 0.00` on every restart (five on 08-06). | ⚠️ **STILL BLOCKED, and T1 did NOT answer it. Do not read the T1 close as clearing this.** T1 measured the **trade** tape; T18 is about **book** frames, and those are a different subject with a different verdict. The same observability line shows the book path is genuinely lossy where the trade path is not: queue-overflow drops over 3h53m were **mbp 50,625, mbo 39,194, bbo 18,020 against trade 742**. So "is GC's 2.95 frames/s a tape symptom or a gate that needs moving" is still open, and now has a named candidate mechanism that T1 ruled out for trades but not for depth. **Its own measurement is required**, on the same shape as T1: compare received book frames against an independent producer, per minute. ~~Two sub-items unchanged: instrument the reset so time-in-UNKNOWN is measurable, then decide whether 3000 is right.~~ 🔎 **MEASURED 2026-08-13 (D208), and the answer is "neither sub-item as written".** Status and detail in `work-inventory.md` per D196; the three results that change this row are: the 3000-frame gate reproduces exactly on **110 recoveries over 7 days** (`sample_count` 3000-3035, fill 0.2500-0.2529, no exceptions on any product), so the gate is confirmed and is not the problem. Time-in-UNKNOWN measured from gap analysis on `liquidity_regimes` is **at least 40.9 / 63.3 / 43.7 minutes** (ES/GC/NQ) against the 4.8 / 17.0 / 8.9 this row predicts, and an independent estimate from T16's cycle counts puts the mean at **103.5 / 109.2 / 104.4 minutes**, product-independent to within 6%. **A refill that takes the same time on a product with 3.5x the frame cadence is not rate-limited by cadence**, which is what makes "decide whether 3000 is right" the wrong question and closes the "is 2.95 frames/s a tape symptom or a gate" framing above from the other side: even if the cadence answer is "tape symptom", moving the gate does not buy the time back. 📌 **The restart clause in the left cell is refuted.** Reconnects run at **11.1 / 0.3 / 0.7 per day** against the ~133 / ~28 / ~62 that clause needs, and recoveries spread flat across all 24 hours. **At least 2.0 clears/day on GC and 2.6 on NQ have no identified source**, and no reset writes a row, so instrumenting the reset is now the whole of the next step rather than a prerequisite to it. | M |
| ~~**T11**~~ | ~~Warm-up gate ignores the tracker's graduated availability, and duplicates the 20~~ | ✅ **SHIPPED 2026-08-12 (`16345ea`), closed in `work-inventory.md` (`d70d2c9`), and HALF the row was already true before the work.** `context_engine.py:578-580` now reads `warm_up_buckets` from the tracker's own config with the dataclass default as the fallback, so there is no second copy of the figure left in that module to drift. The graduated half needed nothing: `classify_svi` never applied the warm-up arm, which is what already recovered the [5, 20) band. 📊 **The measurement that re-scoped it:** over 7 days no SVI failure class traces to the literal. 216 degraded findings split `stale_clock` 102 and `warmup` 114, and that `warmup` is the tracker reporting fewer than `directional_min_buckets`, which a threshold of 20 cannot reach. | ~~S~~ **Done** |

### Carried over, ruled, ready to build

A1 to A5, B1 to B3, C1 to C3 are **RULED** (bolded option in each). **A3 interacts directly with the
SVI findings**: it is a workaround for a degrade whose root cause is now understood, so it should be
sequenced with T7/T11 rather than built blind.

⚠️ **A3 update 2026-08-13 (D209). That sequencing note was right and its two gates are now both spent,
which is what let the measurement happen.** T7 closed DO-NOT-RECALIBRATE on 08-12 and T11 shipped as
`16345ea`, so A3 became workable and was re-measured rather than built. **The ruled option (c) turns
out not to be implementable, and neither is (b)**; see the annotated row above and the
`work-inventory.md` row for the numbers. The root cause the note refers to has also moved: it is not
T7 or T11 but **T5**, re-opened as D203. The 114 `warmup` degrades are the tracker sitting below
`directional_min_buckets` because the overnight seed cannot fill it, which is T5's defect arriving in
the specialist layer, and no change at `_fstate` can put tape back that was never replayed.

### Open from the chart investigation

| ID | Item |
|---|---|
| ~~**T2**~~ | ✅ **ROOTED 2026-08-12 (`54bd70c`), and the fix is written. It is NOT deployed, and the deploy belongs to the other session.** ~~Keep digging on the unrooted ticker-plant `heartbeat_timeout` cycle, or pause?~~ The root is the old rule itself: `HeartbeatManager` reconnected when a *reply* did not arrive within `interval * 2.5`, which treats reply latency as liveness. `69d9d9b` measured 852 heartbeats over 19.7h at RTT p50 33.2 ms but p99 18.0 s and max 101.2 s, so the rule tore down sessions that were carrying ticks, and the loop returned on timeout to force the reconnect, which is what makes it cycle. **The control settled it:** `LiveBarClient` on the other plant already keyed on frame arrival, and the healthy path did not have the alleged cause. ~~⚠️ **The bridge is running the rollback image**, so `rithmic.heartbeat_unanswered` appears 0 times while `heartbeat_timeout` still fires every ~6 minutes. That zero is the proof the fix is not live, not that it failed.~~ ✅ **DEPLOYED 2026-08-13, so that warning is spent.** `deploy.ps1` recreated `booksmart-rithmic-bridge-1` at `05:24:14Z` on the same image ID as `booksmart-rithmic-bridge:latest`, and `rithmic.heartbeat_loop_started` now carries `stale_threshold_ms: 90000` at a 30 s send interval, which is the field `69d9d9b` added. ⏳ **What is left on this row is observation, not work**, and it needs hours: `heartbeat_timeout` should get rarer without vanishing, and `heartbeat_unanswered` should start appearing on its own. |
| ~~**T4**~~ | ✅ **CLOSED 2026-08-13 on the post-deploy re-measurement. See D201.** ~~Backfill login storm as its own item: 441 logins in 20 minutes, each capable of evicting the live bar session~~ It was the third face of #161 / T19 and it went with them: **10** history-plant logins in the same 20-minute post-start window against 441, all inside a 32-second span, and 0 busy retries. ⚠️ **What did NOT close is the eviction itself.** Two `live_bar_forced_logout` events survive, each within 14 ms of a login, so the plant still evicts the live-bar session twice per restart; that belongs to the paused one-session-per-plant work, not here. |

### Also outstanding, surfaced during the Docker bring-up

| ID | Item | Note |
|---|---|---|
| ~~**T13**~~ | ~~`CADDY_DOMAIN` is in `.env.example` but not `.env.prod`~~ | ⛔ **CLOSED NOT-A-DEFECT 2026-08-12 (`54bd70c`), reversing the recommendation rather than the observation.** The absence is real, confirmed by a name-only grep, but `deploy-notes.md:102` records it as deliberate: the value is per-invocation, `localhost` locally against a public hostname in production, so writing it into `.env.prod` hard-codes one environment into the other. `deploy-notes.md:136` already called it confirmed rather than latent. The error-if-unset form is the right design, because a default would silently provision TLS for the wrong host. |
| **T15** | `booksmart-es` took SIGKILL 137 on shutdown | 🔎 **DIAGNOSED 2026-08-13 in `work-inventory.md` (D204). ~~Did not exit within the 60s grace.~~ There is no 60 s grace: `Config.StopTimeout` is 1 on all eight containers, including stock images and a bare `docker run`, so it is this daemon's default and not anything the repo sets.** ✅ Probed on a throwaway alpine that ignores SIGTERM: `docker stop` returned in **1,557 ms** at **ExitCode 137**, and **10,514 ms** with `--stop-timeout 10`. ⚠️ The teardown at `main.py:6117-6175` allows **5.0 s for one step alone** (`:6153`), so the app's own budget is 5x the grace and `BookSmart shut down cleanly` (`:6175`) ~~is unreachable~~ **is at risk**. 🔴 **Corrected 2026-08-13 (D214): "unreachable" was asserted and never tested, and this is the flat unhedged copy the review flagged as having propagated.** The row's own free settlement, grepping the logs for that line, was never run. 🔴 **Not ES-specific**: all three carry the same 1 s and the same teardown, so GC and NQ are predicted to take 137 too. ✅ **That prediction was already closed by D54 in `work-inventory.md:194`** (four Python services 137, bridge 143, caddy/timescaledb/nats 0), which D204 marked "not measured" while proposing a probe costing a live restart. 🔴 **It reaches Postgres**: `timescaledb` shares the 1 s, and its current run opened `database system was not properly shut down; automatic recovery in progress`, 4.67 s of redo, **57.7 s unavailable**. Surfaced, not patched; the exact `stop_grace_period` change and its recreate cost are on the row. |
| ~~**T16**~~ | ~~ES/NQ per-specialist degrade detail~~ | ✅ **MEASURED AND CLOSED 2026-08-13 in `work-inventory.md` (D202).** Both tables now sit beside GC's in `tasks/specialist-darkness-diagnosis-2026-08-06.md`, with GC re-run on the same 7d window (2,166 rows, 120 panels each). Degraded: **NQ 53.2% > ES 49.6% > GC 43.1%**, cross-checked against A3's independent `svi` figures to within 1.2 points on all three. 🔴 **The finding is NQ `options`: absent on 86 of 120 cycles, in 14 runs whose longest is 21 consecutive cycles, about 29 hours.** ES 38.3% and GC 29.8% arrive in short scattered runs instead, so NQ is a sustained outage rather than a higher rate of the same thing. Surfaced, not patched. ⚠️ **It also refutes a T18 premise:** ES has 3.5x GC's book cadence yet MORE `book_regime_unknown` (44.2% against 32.2%), and the runs are short and scattered on all three, so that gate re-opens during normal running rather than at startup. **Read T18 again before working it.** |

---

## Decisions recorded this session

🛑 **CLOSED TO NEW NUMBERS, 2026-08-14 (D241).** The rows below stay exactly as they are and every
reference to them stays valid. New `Dnnn` rows are allocated only in `docs/work-inventory.md` from
now on, because two files drawing from one counter is what produced the D193 and D194 duplicates and
this file kept allocating as recently as D217 and D218 on 2026-08-13. A decision taken while working
on this sprint goes in the inventory and is cited here by number.

| # | Decision | Reasoning | Reversible? |
|---|---|---|---|
| **D169** | **Probe 2's time-weighted staleness numbers DISCARDED, not reported.** | They were dominated by a single 232,149s (64.5h) interval matching the known 07-30 to 08-04 outage plus the GC GCQ6 to GCZ6 repoint. A sum dominated by one episode is not a rate. Replaced with an exact gate reconstruction over a clean 48h window with intervals over 2h excluded and reported separately. | n/a. |
| **D170** | **`T` item namespace instead of extending `#nnn`.** | A concurrent session shares this working tree with no branches, so no collision ever warns you. A separate namespace cannot collide. | Yes. |
| **D171** | **This sprint gets its own doc rather than an inline block in `work-inventory.md`.** | Matches the established pattern for bounded surfaces, and avoids a large edit to a 576KB file that a concurrent session also writes to. A pointer block goes into the inventory instead. | Yes. |
| **D193** | **T1 is CLOSED with the deficit CONFIRMED and decomposed, not refuted.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | The gate existed because the deficit had no mechanism. It now has one, and a split: captured 40.8% / 57.5% / 44.1%, made of whole dark minutes (34.8% to 46.6%), partial loss inside captured minutes (7.7% to 12.6%), and the rest intact. Two exclusions already stood and both survive: the DB writer (#156) and the bridge (`0fe47fe`). What is new is the **shape** of the loss, and it is what lifts the gate: on a healthy window the pipeline reproduces Rithmic's own aggregation **exactly** (462 of 462 minutes, alignment sweep at 0.00% against 53% to 120% at neighbouring offsets), so there is no systematic per-tick loss to find. The work is uptime. **The rider is not optional**: the missing volume is biased toward busy minutes by 1.27x to 2.32x, so "T1 is closed" must never be read as "the tick tape is a safe calibration base". | Yes, and cheaply. The finding is one full-outer SQL reconciliation; re-run it on any fresh window. |
| **D194** | **The first version of D193 was WRONG and is recorded rather than quietly corrected.** | It claimed the 70% deficit was a measurement artifact and the tape lost nothing. That came from an **inner** join on one clean 3h45m window, where 462 of 462 minutes did match exactly. An inner join cannot see bar-only minutes or partial shortfall, which is exactly where the volume goes, so the method could only ever return the answer it returned. Adversarial review (codex, xhigh) returned REFUTED on the grounds that the result generalised only to minutes where both sources already had data; the full-outer re-run confirmed the reviewer and produced the 12.6% partial-shortfall term the inner join had hidden. **Kept because the failure mode is reusable**: a join that selects on both sides being present cannot measure absence, and a single healthy window is not a sample. This is the same shape as the original T1 error, which also compared a convenient aggregate rather than the thing in question. | n/a. It is a record. |
| **D195** | **T17 closed on verification rather than implemented.** Taken autonomously on 2026-08-13 under the operator's standing instruction to work the priority list and take the recommendation. | It was already shipped as `b7674da` on 2026-08-12, both halves, and the recommended branch was taken on the parenthetical half as well. Writing the hydrate again would have been the third stale-row rewrite this session after T8 and T12. 📌 **The pattern is now worth stating**: three of the first four items worked in this sprint were already done, so **verify the row against the tree before planning any T item**. The sprint doc was written on 2026-08-06 and the tree moved under it. | Reversible: the row is struck, not deleted, and the code it points at is in `main`. |
| **D196** | **`work-inventory.md` is the single source of truth for `T` item status; this document's status column is derived and gets synced, not independently maintained.** Taken autonomously on 2026-08-13. | The two registers had diverged **in both directions**. This file still showed T5, T7, T11 and T13 as open when work-inventory had closed all four on 2026-08-12, and it did not carry `T19` at all, which is the only row marked 🔴 and is the dominant source of the `warmup` DEFER. A priority list built from this file therefore queued three finished items and missed the live one. `AGENTS.md` already ranks work-inventory above the owning sprint document, so this ratifies the existing order rather than inventing one. 📌 **Maintaining two statuses is what produced the divergence**, so the fix is one owner and a derived copy, not more diligence. | Reversible: no row is deleted, only struck, and both files keep their own narrative. |
| **D197** | **My 2026-08-13 note reopening T7 is WITHDRAWN, and recorded rather than deleted.** Written on the T7 row a day before it was checked against either the code or the authoritative register. | It claimed `bucket_volume` is "fitted to received ticks" and recommended deriving the target from `minute_bars`. **Both halves fail on a reading of the code.** The tracker closes a bucket on **received** volume (`tracker.py:133`), so a `minute_bars` figure cannot be applied to that threshold at all; and the thresholds were never fitted to received ticks, the templates record them as **0.43% of exchange ADV, measured**. Adversarial review (codex, xhigh) returned this and both facts were then confirmed directly in the files. 📌 **The failure mode is the reusable part, and it is a new one, not a repeat of D194:** a true measurement (the tape is missing 42% to 59% of volume, biased 1.27x to 2.32x toward busy minutes) was applied to a consumer that does not read the quantity measured. **State the target in the unit the consumer consumes before quoting a complete-market figure at it.** ⚠️ **It also shows the cost of the divergence D196 fixes**: the row had already been closed DO-NOT-RECALIBRATE in `work-inventory.md` on 2026-08-12, and reading that register first would have stopped the note being written. | n/a. It is a record. The row returns to its 08-12 verdict. |
| **D198** | **T19 is fixed by hoisting one check inside `_fill_chunk`, and NEITHER of the two options this row costed is taken.** Shipped as `cc25aef` on 2026-08-13 under the operator's explicit instruction to run the hoist red first. | T19 costed "seed before the backfill" and "run the backfill concurrently", both of which reorder startup on the live path of three products. The measurement made both unnecessary: 98.8% to 99.4% of the backfill holding SVI cold was fetched and then discarded by `_live_trades_present`, which ran **after** the fetch. Asking the same question first costs one indexed `LIMIT 1` and removes the fetch, so the window collapses without the startup order changing at all. 📌 **The reusable part is that the cheapest fix was one layer below where both options were aimed.** Both were designed against the symptom (the backfill takes 27 minutes) rather than against the measurement (99% of it is thrown away), and the measurement only appeared once T19 and #161 were read as one defect. ⚠️ **This is not a stopgap standing in for #161's ruling.** The ruling stops the gaps being re-derived; the hoist makes re-deriving them cheap. Both are still wanted, and the hoist stays correct after the ruling lands. | Yes. One `if` block and a counter; revert is `git revert cc25aef`. |
| **D199** | **The `chunks_skipped_live` counter ships with the hoist rather than being left for later.** | Without it, `backfill.summary` would report `chunks_fetched=1` for a startup that handled 160 chunks, and the `backfill.chunks_fetched` gauge would collapse with nothing recording where the work went. That is a log line describing behaviour the code does not have, which is the defect class this project has already paid for twice. It is also what makes the deploy verifiable: the prediction is `chunks_skipped_live` near the old `chunks_fetched` with `duration_seconds` an order of magnitude lower, and there is no way to check that without the counter. | Yes, but reverting it would restore the false summary. |
| **D200** | **The hoist is DEPLOYED and the prediction D199 was written to make checkable held.** Deployed as `395f2ea-dirty` on 2026-08-13 under the operator's standing instruction that the deploy was authorised. | 📊 **Measured on the first start of the new image**, containers up `05:24:18Z`. `backfill.summary` reads GC `gaps=162 chunks_fetched=1 chunks_skipped_live=161 duration_seconds=6.393`, ES `167 / 3 / 164 / 16.647`, NQ `166 / 3 / 163 / 11.480`, against 1600.5 / 1634.3 / 1596.4 s before, so **250x / 98x / 139x**. The cold window from container start to `seed.complete` is **44 / 56 / 36 s** against about 1651. `chunks_failed=0` and `synthetic_trades=0` on all three. ✅ **The honesty guard is the check worth having run.** The hoist buys its speed by *declining* to repair a range, so the failure mode that would have looked identical in these numbers is stamping live-owned ranges repaired. `data_coverage` gained **zero** `source=backfill, data_type=trade` rows in the hour after the deploy, only `backfill/minute_bar` and live rows, so nothing was falsely marked. 📌 **Two things the deploy proved that were not its subject.** The pre-deploy config-hash check held: `timescaledb` and `nats` stayed `Running` rather than being recreated, so the 65,050-row loss of 2026-08-12 did not repeat. And `deploy.ps1` recreated `booksmart-rithmic-bridge-1`, which cleared **T2**'s blocker as a side effect: four bridge fixes that were merged but not running are now running, confirmed by image ID and by `rithmic.heartbeat_loop_started` carrying `stale_threshold_ms: 90000`. | Yes. `.\scripts\deploy.ps1 -Rollback` restores the previous image; the hoist itself reverts with `git revert cc25aef`. |
| **D201** | **T4 is CLOSED on the re-measurement, and the eviction mechanism it shares a family with is explicitly NOT closed with it.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | The row's subject is the storm, and the storm is measured gone: **10** history-plant logins in the same 20-minute post-start window against **441**, all inside a 32-second span rather than spread across the window, and **0** busy retries. That is the whole of what the row claims, so the row closes. 📌 **The judgement is where the residual goes.** Two `rithmic.live_bar_forced_logout` events survive, each within 14 ms of a login, which is the exact signature `history-plant-is-one-session` was written from. Filing those under T4 would keep a finished measurement open on a defect it never measured; closing them silently would lose them. Both are worse than handing them to the paused work that owns the one-session-per-plant limit. ⚠️ **So "T4 closed" must never be read as "the history plant no longer evicts the live-bar session".** It evicts twice per restart instead of hundreds of times, and the cost per restart is now seconds rather than the 2 to 6 RTH minutes on record. | Reversible: the row is marked CLOSED carrying its numbers and the window that produced them, so a re-measure re-opens it. |
| **D202** | **T16 is CLOSED as measured, and the two things it found are routed rather than absorbed into it.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | The row asked for a table and the table exists, so the row closes; what it found belongs elsewhere. **NQ `options` absent on 86 of 120 cycles goes out as its own defect** (surfaced, not patched), because it is a product-coverage failure rather than a fact about degrade rates, and burying it inside a closed measurement row is how it would be lost. **The `book_regime_unknown` result goes to T18**, because it refutes that row's premise rather than adding to this one. 📌 **The method is the reusable part, and it is what separated the two:** the counts alone say ES `options` 46 and NQ 86, which reads as the same defect at different intensities. Run lengths say otherwise. NQ is 14 runs with a longest of 21 while ES is 25 runs with a longest of 9, so one is a sustained outage and the other is per-cycle flakiness, and they need different fixes. **A count answers "how much"; only the shape answers "what kind".** ✅ **The prediction was recorded before the probe ran and one of five was refuted**, which is what makes the ES-vs-GC liquidity result evidence rather than a story fitted afterwards. | Reversible: the row is struck carrying its window and its numbers, and every figure comes from one SQL probe that re-runs on any window. |
| **D203** | **T6 stays OPEN on a clean start, and T5 is RE-OPENED by the same probe that cleared it.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | T6's own signature is absent: `ed7592a` is an ancestor of the deployed `395f2ea`, the gauges exist from the `05:24:18Z` start, and the `completed=0 or replay_rows=0` query returns **0 rows** against GC 5,364 / ES 8,415 / NQ 11,003 replayed. **The row still does not close, because one clean start is not evidence of absence for a defect already established as intermittent**; what it gains is a working trap, so the next occurrence is a metric rather than a log hunt. ⚠️ **The same gauges re-open T5.** Seed yield is ES **2**, GC **11**, NQ **7** buckets against `warm_up_buckets = 20`, where the 08-12 close recorded 137 / 128 / 153. 🕐 **The cause is the clock, and the control is what proved it.** The `cc25aef` hoist deployed between the two measurements and was the obvious suspect; the rows standing in `trades` for today's window are GC 5,364 / ES 8,415 / NQ 11,012 against those same `replay_rows`, so **the seeder replayed everything present** and the hoist is exonerated. ESU6 carries 12,314 trades in the 05Z hour against 271,675 at 14Z (**22x**; NQ 11x, GC 2.2x), the close was measured at `19:09Z`, and T5's own incidents were at `05:23` and `08:07`. 📌 **The reusable part is about the close, not the defect: a "does not reproduce" measured once, at an hour 22x more favourable than the hour the incident was filed at, is not a refutation.** ✅ **The mechanism is now exact rather than suspected**, seeded buckets = floor(replayed volume / `bucket_volume`), which makes the deficit arithmetic: **ES cannot reach even `directional_min_buckets = 5` from an overnight seed** (20,000 volume needed, 9,626 available), independently consistent with T16's ES `svi` at 70.0% degraded. ⛔ Surfaced, not patched. | Reversible: nothing was changed. Both rows carry the probe and its numbers, so a start at a busy hour re-measures rather than re-argues. |
| **D204** | **T15 is diagnosed rather than filed, the fix is written out rather than applied, and the row's premise is refuted on the way.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | The row said the container failed to exit within a 60 s grace. **There is no 60 s grace.** `Config.StopTimeout` is **1** on all eight containers including stock `nats`, `timescaledb`, `caddy` and a throwaway made with a bare `docker run`, and `docker-compose.yml` sets no `stop_grace_period` at all, so it is the daemon default. Probed on an alpine that ignores SIGTERM: `docker stop` in **1,557 ms** at **ExitCode 137**, against **10,514 ms** with `--stop-timeout 10`. 📌 **The reusable part is that the probe was also the control, and it cost nothing.** The natural probe here is a live restart, which is expensive and was not authorised; a throwaway container answers the same question exactly, because the alleged cause is a daemon-level default and therefore reproduces outside the product entirely. **When the alleged cause is infrastructure rather than application, the control can be a container you create for the purpose.** ✅ **Exit 137 rather than 143 is what cleared the application:** PID 1 is `python -m booksmart` with no shell wrapper and `main.py:6015-6017` handles SIGTERM, so the signal is caught and the teardown starts. The contradiction is then arithmetic: `main.py:6153` allows 5.0 s for one teardown step against a 1 s grace. 🔴 **Two consequences are recorded that the row never claimed.** It is not ES-specific, since all three products carry the same grace and teardown, so "ES only" is predicted to be a reporting artifact (not measured, it costs a restart). And it reaches Postgres: `timescaledb` shares the 1 s, and its current run opened `database system was not properly shut down; automatic recovery in progress` with 4.67 s of redo and **57.7 s unavailable**. ⚠️ **`deploy-notes.md:161-174` is corrected only by addition, not overturned:** the 2026-08-12 recreate really was the config-hash mismatch, and that stands; the crash recovery inside it is a second link that had not been named. ⛔ **Not applied**, because the fix recreates every service including `timescaledb`, which is the expensive one, so it is the operator's window to choose. The exact keys, values and the pin are on the row. | Reversible: nothing in the tree changed. The row carries the probe, so it re-measures in one command on any machine. |
| **D205** | **T10 is answered as a design question with options rather than decided, and the one defect-shaped part inside it is routed out.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | The row is explicitly a design question, and the standing rule is that a design question gets the options and the tradeoffs rather than the minimum implementation, so nothing was changed. What the re-measurement does is make the options arguable: **corr(short, long) is 0.802 / 0.704 / 0.843**, so `long` is far more redundant than the row's 0.473 claimed, and the effective sample the long window buys is **1.32x to 1.77x** against a nominal 5x. That kills option B (retune `long_window`) outright, which is worth more than adding an option, and it is why B is recorded as refuted rather than dropped. 📌 **The reusable part is that a stale register row can be wrong in the direction that flatters it.** Both of T10's numbers failed to reproduce, and in each case the true value made the row's own thesis stronger. **Re-measure a row before working it even when you agree with its conclusion**, because the conclusion surviving is not evidence the numbers did; this is the third row this sprint whose figures moved under it. ✅ **My own prediction was refuted too and is kept:** I predicted mean `persistence_lag1` of 0.15 to 0.45 as the mechanism behind the variance floor, and measured -0.0090 / 0.0877 / -0.0007 with a near-coin-flip sign. The mechanism is the opposite shape, slow variation rather than bucket-to-bucket persistence, and it is labelled as inferred from those numbers rather than measured. 🔴 **The product-blind `_SVI_PRESSURE_EXTREME_THRESHOLD = 0.25` goes out as its own defect** rather than being absorbed into the design discussion, because it is T9's shape on the live trigger path and it would be lost inside a row nobody is scheduled to implement. | Reversible: nothing was changed. The row carries both probes and every figure, so any option can be re-costed on a fresh window. |
| **D206** | **The `3456347-dirty` deploy was taken on another session's committed work rather than waiting for that session to ship it, in order to close the template hazard.** Taken autonomously on 2026-08-13 under the operator's standing authorisation to deploy. | The hazard had no owner who could close it faster: the code half was already committed at `57e20c7` with its tests, `config/` was already live, and every minute of waiting was a minute in which a crash on ES or NQ became a crash **loop** under `restart: unless-stopped`. 📌 **The step that makes this defensible rather than reckless is the one that was undone.** Commenting the two yaml lines out restores restart safety in seconds, and that is exactly what was done first; it was then reverted, because with the code committed an inert config line ships T9 dead on arrival, which is the silent-failure class this project has already paid for twice. **A fix that trades a loud failure for a quiet one is not a fix.** ✅ **Gates run before, not assumed:** full suite **5505 passed / 27 skipped**, ruff clean, and the two directly affected test files green on their own first. ✅ **Verified after, not read off the exit code:** the probe that was red is green on all three (ES `0.065`, NQ `0.075`, GC `None`), and `timescaledb` and `nats` stayed `Running` rather than being recreated, so no tape was paid for it. | Yes. `.\scripts\deploy.ps1 -Rollback` restores the previous image, and the rollback target is the `395f2ea-dirty` build that had run cleanly for an hour. |
| **D207** | **#161's second half is DEFERRED rather than built, and the row's own recommendation is declined.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | 📊 **The economics the design was costed against no longer exist.** The ruling exists to stop the backfill re-deriving the same unfillable ranges every boot, and that cost **1600.5 / 1634.3 / 1596.4 s** when the row was written. On the two starts since the hoist it is **6.4 / 16.6 / 11.5 s**, then **4.3 / 5.3 / 3.8 s**. Changing the coverage ledger on the live startup path of three products to save four seconds is the trade the blast-radius rule exists to refuse. ⚠️ **There is a second argument the row does not raise, and it is the stronger one.** `_live_trades_present` is deliberately loose: a `SELECT 1 ... LIMIT 1` over a range minutes to hours wide, so any surviving tape near a gap makes it true. That looseness is safe **only because the verdict is re-derived against current data on every boot.** Recording it converts a re-evaluated heuristic into a permanent authoritative claim, and a wrong one then becomes invisible instead of self-correcting. The row already says "do not shorten the loop by loosening `_live_trades_present`"; writing its verdict down is trusting that check more, which is the same direction it warns against. ✅ **The gating condition was checked rather than waived:** the row said to sequence this after #156 deploys, and all four #156 commits are ancestors of the deployed image with **zero** `ingest_loss_events` rows since the `05:24:18Z` start. The deferral is taken with the evidence the row asked for, not instead of it. 🔁 **Removal trigger, which is what makes this a recorded decision and not a default:** re-open when `backfill.summary duration_seconds` exceeds **60 s** on any product, or `gaps` exceeds **400** (163 / 166 / 165 today and flat across two starts). Both are already logged and gauged, so watching the trigger costs nothing. **What is NOT ruled is that the ledger is a bad design.** It is a good one; it is not worth its blast radius at four seconds. | Yes, trivially. Nothing was built, and the design as written on the row stands unmodified if the trigger fires. |
| **D208** | **T18's two sub-items are re-ordered on measurement: sub-item 2 is refuted as framed and must not be worked, and sub-item 1 becomes the whole of the next step.** Taken autonomously on 2026-08-13 under the operator's standing instruction to decide and record. | The row's second sub-item is "decide whether 3000 is right", which presumes the warm-up duration is what costs the UNKNOWN time. **Measured, it is not.** The gate itself reproduces perfectly on 110 recoveries (`sample_count` 3000-3035, fill 0.2500-0.2529), so there is nothing wrong with it; but time-in-UNKNOWN is **40.9 / 63.3 / 43.7 minutes at a floor** against the 4.8 / 17.0 / 8.9 the frame-cadence model predicts. Lowering 3000 buys back the small part, so working sub-item 2 would spend effort on 12% to 27% of the cost at most, and on the ES side under 12%. 📌 **The reusable part is that two datasets sharing no table is worth more than a bigger sample from one.** The gap analysis (`liquidity_regimes` alone) and the cycle-count estimate (T16's `staging_specialist_findings` against recovery counts) were built independently and land at the same product-independent answer, ~105 minutes on all three. **A product-independent result where the model predicts a 3.5x product spread is a refutation of the model, not a noisy confirmation of it**, and neither dataset alone could have shown that. ✅ **It also explains T16's refutation completely, which is the check that makes the rest credible.** If a clear costs about the same everywhere, the UNKNOWN rate must track the clear count: percentage points of `book_regime_unknown` per clear are **1.03 / 1.07 / 1.04**. ES leads that table because it is cleared most often, not because ES is slower, and T16 could only observe the ordering without the cause. ❌ **My leading hypothesis was refuted by an order of magnitude and is recorded so it is not re-opened.** `main.py:5429 heatmap.reset_session()` is genuinely unconditional where `svi.on_feed_gap()` and the `delta` feed-gap branch two lines above both got #117 treatment, and it does clear `_regime_frames`; it needed ES ~133 / GC ~28 / NQ ~62 reconnects per day and the measured rate is 11.1 / 0.3 / 0.7, so it explains about 8% of ES and 1% of the other two. **A real inconsistency that is not the cause of the symptom it was reached for is still worth fixing, and is still not the answer.** ⛔ Surfaced, not patched, per the no-autonomous-fixes rule. | Reversible: nothing was changed. Both probes are recorded on the row and re-run on any window; a re-measure that contradicts these numbers re-orders the sub-items back. |
| **D209** | **A3 is NOT built, and the reason is that the option the operator ruled describes something the data does not contain.** Surfaced for re-ruling rather than decided, because declining to build ruled work is not a call I get to make alone. | A3 ruled option (c), "let SVI alone pass through in a degraded-but-usable state". 📊 **There is no such state.** All **204** degraded svi findings over 7 days carry `state='NEUTRAL'`, which is `_defer` writing `DEFER_STATE['svi']`, and **115** of the 160 non-degraded findings carry `NEUTRAL` as a genuine tracker read. Returning `f.state` therefore publishes the placeholder as an answer at a 204-to-115 ratio, with `degraded` the only bit that ever separated them. Option (b), "contribute at reduced weight", fails on the same fact: `warmup` (114) is `WARMING_UP`, absent from `_SVI_BIAS`, and `stale_clock` (90) has a real label that `classify_svi` never writes into the Finding because it defers at `:246-248` before reading it at `:250`. 📌 **The reusable part is that a ruling can be sound and still be undecidable, when the option set was written from code shape rather than from data.** All three options were framed at `_fstate`, which is where the flag is read; the fact that decides them lives at `classify_svi`, which is where the state is or is not produced. **When options are drawn at the wrong layer, picking well among them cannot help.** ✅ **The register's own blast-radius claim was refuted in passing, and in the direction that made A3 look more important than it is:** "one change moves every rule at once" is wrong, because `None` and `"NEUTRAL"` are equally false at every other `_fstate(svi)` site (ABSORBING at `:437`, `:533`, `:955`; CHOPPY at `:568`; TRENDING_*/DRIFT_* at `:825`, `:832`) and R7 never reads svi. **Exactly one branch moves, the COILING arm at `:844`.** ~~⚠️ **That one branch is still why it must not ship quietly:** all 204 degraded cycles are currently BALANCE and all 22 COILING cycles are non-degraded, so A3 makes up to 204 cycles COILING-eligible against 22 today, on a qualifying condition that is the DEFER placeholder. Per `no-shadow-launch-straight-to-live` anything making the system more active is flagged before it ships.~~ 🔴 **That paragraph is WRONG and is withdrawn (D211). A3 cannot emit one extra signal.** A 60,000-case field-level diff of `MechDirective` under the mutation changes **only `regime`**, never `bias`, `conviction`, `tier` or `rules_fired`, and the emission gate at `orchestrator.py:4057` reads `bias` and `tier` and never `regime`, so all 204 cycles still decline on `MECH_WAIT`. The real cost is a false label on a stand-aside card, a truthfulness question rather than an activity risk. The measured ceiling is **49 to 76 COILING cycles (2.2x to 3.5x)**, not "up to 204". 🔁 **Routing:** the `warmup` half (114, 56% of degrades) is **T5**, not A3. | Reversible: nothing was built or changed. The row carries the probe and every figure, and a re-ruling of (a) / (b) / (c) / (d) re-decides it in one line. |
| **D210** | **NQ's options outage is rooted and gets its own row, T20.** It is a cold start multiplied by an RTH poll gate, not a coverage, subscription or symbol-resolution defect. Surfaced finished-but-unapplied; the fix edits the live emission path. | 📊 NQ absent on 87/121 cycles (71.9 %) against ES 46/120 and GC 25/121. 🔴 The absent key is **`hedging_pressure`, not `options`**: `mech_dimensions.py:835-837` returns `None` unless it is a dict (filled `no_own_input` at `:1196-1198`) and `context_engine.py:216-217` assigns it unconditionally. `options/engine.py:101` is a per-process sticky field assigned only at `:191` and `:1234`, **never reset, never hydrated**, so every restart wipes it. `products/nq.py:81` `rth_only=True` gates `is_poll_window_open` (`cboe_feed.py:183-190`), so NQ cannot repopulate until the next NDX RTH window. ✅ Caught live: NQ's poll job returned in **0.76 ms** while ES ran real pipelines of 278 s and 413 s. ✅ Control: no other dimension emits `no_own_input` on any product (0.0 % across all 18 pairs). ❌ **Premise trap corrected in the same pass:** ES and NQ are on a **third** provider, `cboe`, and `AGENTS.md` said there were two options paths. | Reversible: diagnosis only, nothing built. The proposed `hydrate_latest()` is written out on T20 and restores parity with in-process behaviour rather than adding a tolerance. |
| **D211** | **A3's do-not-build verdict stands, but the emission argument under it was wrong and is withdrawn.** Recorded because the corrected argument is both stronger and smaller: A3 is a truthfulness defect, not an activity risk. | ✅ 60,000-case randomized field diff of `MechDirective` under the `_fstate` mutation: **only `regime` ever differs**, only ever `BALANCE -> COILING`; `bias`, `conviction`, `primary_p`, `rules_fired` and the rest are byte-identical. ❌ The emission gate at `orchestrator.py:4057` reads `bias` and `tier`, never `regime`, so **zero additional signals, structurally**, and invoking `no-shadow-launch-straight-to-live` was wrong. 📊 The ceiling is measurable after all: 21 of 204 already fired a WAIT-class rule, and `vol_30m` reconstructs from `booksmart_data.regime_transitions` (validated 19/21 control rows on QUIET), giving **49 to 76, or 2.2x to 3.5x**, against the "up to 10.3x, unmeasurable" the row claimed. 🔴 **The load-bearing argument was the one the row did not have:** `tests/ai` goes 1357 passed to 4 failed under the mutation, and **none of the four is svi** (`test_mech_dimensions_large_trades.py:536` plus two volume_profile and one liquidity), so `_fstate` is a mutation-pinned cross-dimension contract. 📌 Reusable: a blast-radius claim argued from call sites is a hypothesis; the field-level diff is the measurement, and here it moved the verdict's *size* by 3x while leaving its *direction* intact. | Reversible: register text only. If A3 is ever wanted, the residue belongs at `_select_regime` behind an explicit degraded-svi predicate, never at `_fstate`. |
| **D212** | **D205 is refuted and its recorded "B never" is withdrawn.** T10 must be fully re-measured with a depth filter before any of its four options is acted on. | 🔴 The contaminant is warm-up, and one stored column exposes it: `buckets_completed` (`core/models.py:246`) is cleared by `reset_session()` with the deque (`tracker.py:622-639`). D205 pooled without it. **Not-full rows are ES 73.7 %, GC 51.9 %, NQ 61.5 %**, and 81/90/130 rows sit at `<= 10` buckets where long **is** short and corr is exactly 1.000. ✅ On a full window: corr **0.358 / 0.476 / 0.581** against the sqrt(10/50) = 0.447 floor and sd ratio **2.53 / 2.28 / 2.14** against sqrt(5). **GC's 0.476 all but reproduces the original row's 0.473**, so the row D205 overturned was correctly scoped. ❌ `abs(long) > 0.05` fires **0/93, 4/340, 0/212** when warm, so the original "far below the neutral threshold" complaint was right. ❌ The 0.25 threshold's two GC firings are `buckets_completed` 1 and 2; full-window p99.7 is **0.0337 / 0.0514 / 0.0403**, so option D built from D205's pooled percentiles would ship an inert threshold **and would review clean**. 📌 Reusable: a mixture of warmed and warming rows produces a correlation that looks like a property of the statistic. Split on the depth column before drawing any conclusion from a windowed estimator. | Reversible: register text only, nothing built. The "never" is struck so it cannot be inherited; the re-measurement is the next unit of work. |
| **D213** | **Four of D208's seven claims are refuted, and its ruling that T18 sub-item 2 "must not be worked" is inverted and withdrawn.** Claim 1, the gate itself, reproduces on a larger sample and stands. | ❌ **Claim 2's bound points the wrong way:** measured pre-clear age is **35.4 / 36.1 / 30.6 min** against the **7.1 / 9.7 / 8.0** ordinary gap that was subtracted, so the estimator is a ceiling that overstates by ~3x, not a floor. Correct figure: median time-in-UNKNOWN **13.1 / 18.4 / 10.0 min**. ❌ **Claim 4 rested on an impossible input:** `heatmap.py:175` caps capture at **10.0 f/s** (`config.py:19`), so ES's 10.43 f/s is not a book-frame rate and the 4.8 min under it is below the physical floor. Measured directly: **ES 13.7 / GC 16.5 / NQ 10.2 min**, a 1.6x spread ordered as cadence predicts, validating the model on two of three products. ❌ **Claim 5 is claim 3 divided by 100.8**, not an independent confirmation, and it was billed as the strongest evidence. ❌ **The "two datasets agree to 6 %" cross-check fails**: the estimates differ by 2.5x/1.7x/2.4x with opposite product patterns; the apparent product-independence is common-mode, one compose stack, with ~35 % of the window not running. ✅ **The unattributed residual is process start**, `heatmap.py:78`, at **27/29/28 restarts per 7 days**, found with one query over stored history that the row said could not answer it (84 of 84 restarts followed by a ~3000-frame recovery). 🔴 **The inverted ruling:** cost-per-clear divided total time by `recoveries`, which the row itself calls a **floor** on clears, so it returned a ceiling and compared it to the per-clear warm-up as like for like. With the cost measured at 13.7/16.5/10.2 min the gate is essentially the whole per-clear cost, so **halving 3000 buys back roughly half of it**. | Reversible: register text only. Sub-item 2 is reporting-only under the no-autonomous-fix rule and is a real design call, since a shorter window makes the bid/ask skew estimate noisier. |
| **D214** | **T15's conclusion survives but two of its inferential steps do not, and its proposed pin is withdrawn rather than written.** | ❌ **"137 rather than 143 clears the application" is a non-sequitur, killed experimentally:** a child installing `loop.add_signal_handler` exactly as `main.py:6015-6017` and then blocking the loop so the callback can never run exits **137**; a child installing nothing exits **143**. `add_signal_handler` replaces SIGTERM's default disposition, so 143 was never available and 137 cannot exclude the blocked-loop case the argument claimed to exclude. The positive control was in the same register: D54 records the C# bridge at 143. ❌ **"Not measured" was wrong:** D54 at `work-inventory.md:194` had already recorded all four Python services at 137 on a whole-stack stop, so the row proposed a probe costing a live restart for a settled fact. ❌ **The compose-parsing pin is withdrawn** as config-versus-config that no mutation would kill, and it checks one step's budget when the whole teardown shares one grace (`stop_grace_period: 6s` passes it and still dies). The real guard is a timed stop asserting `BookSmart shut down cleanly` appears. ✅ **Crash recovery confirmed a second time, postdating the row:** 1.3 s stop-to-start on 08-13T05:21:36.747Z, `redo starts at 17/D70BF630` **exactly the last periodic checkpoint's lsn, proving no shutdown checkpoint was written**, 61.5 s to ready, 221 connection refusals. ⚠️ Hedge added: D54 records `timescaledb` exiting 0 on a quiet market, so the 1 s grace is fatal **under load**, not deterministically. 📌 Reusable: the row stated two wall-clock problems (`flush_once`, `flush_final`) as control-flow ones. Both are reached; they just do not finish. | Reversible: register text only. The `stop_grace_period` change itself is unchanged and still finished-but-unapplied, awaiting a planned recreate window. |
| **D215** | **The ~4x/day stack recreation gets its own row, T21, opened without a cause rather than with a guess.** It was found twice on the same day by two agents looking for other things, and it had no home, which is the same failure that left the NQ options defect homeless for a day. | 📊 **Measured independently before opening the row**, counting backwards steps in the `component='recorder'`, `metric_name='rows_written'` monotone counter over 7 days: **ES 29, GC 29, NQ 29 = 4.14/day each**, against a stated prediction of 27-29. ✅ **The identical count across three products is the finding:** stack-wide recreations from one cause, not three faults. This also gives the mundane explanation for the product-independence D208 read as significant. ✅ **`RestartCount=0` on all eight containers with `Created` timestamps moving**, so these are recreations, not Docker crash-restarts. 🔴 **It is the amplifier under T18 (the clear count behind the warm-up gate), T20 (the options cold start), T5/T19 (the SVI seed cold window) and T15 (a Postgres crash recovery per stop).** Fixing any one leaves the other three paying 4.14 times a day, which is why it is filed above them rather than inside any of them. ⛔ Cause undetermined; the logs that would settle it were destroyed by the 06:17:28Z recreation, and `scripts/deploy.ps1` is permission-blocked. Four ranked hypotheses are on the row, untested. ⚠️ **Interacts with T15's deploy plan:** `stop_grace_period` moves every service's config hash and forces one recreation each, so T21 should be understood before that window is scheduled. | Reversible: a new row and a measurement, nothing built or changed. |
| **D216** | **`docker events` is refuted as a forensic method on this host, for every question and not just T21.** Recorded as a decision because the next session will otherwise reach for it exactly as I did. | 📊 The daemon's entire retained history is **3 m 33 s deep**: 249 events, of which **243 are healthcheck `exec_*`**. ✅ **Control:** a throwaway alpine container's `create`/`start`/`die` appear correctly, so the buffer works and the query is well formed; a 168 h window returns those 3 events and **nothing else**, not even the 06:17:24Z product-container creations that fall inside it. 🔴 **Cause:** `nats` and `timescaledb` both healthcheck at `interval=5s` and each probe emits 3 events, so the pair alone writes ~1.2 events/s (~104,000/day) and evicts the ring buffer continuously. ⚠️ **Two syntax traps found on the way**, both of which make a working command look like a failed one: `docker events` reads a naked timestamp as **local** time (the same defect as `docker-logs-since-is-a-liar`), and an `--until` in the future makes it **stream rather than return**, which presents as a hang. 🧭 **Replacement is the T6 pattern**, arm a trap rather than query history: a detached `docker events ... >> D:/booksmart-data/docker-events.log` consumes the stream live, is immune to eviction, costs nothing, and answers T21 on the next occurrence, which at 4.14/day is within hours. 📌 **Reusable: an empty result from a working command is not an answer until a control proves the instrument can see anything at all.** Without the throwaway container this would have been written up as "the logs are gone", which is true but misses that the instrument is permanently blind here. | Reversible: a measurement and a recorded method verdict. The proposed recorder is append-only to a data directory and needs the operator to start it. |
| **D217** | **The two live-trades skip sites keep DIFFERENT log reasons, and it is the PRE-fetch one that keeps the old string.** Taken autonomously on 2026-08-13 while fixing the `cc25aef` review findings. | Both sites logged `reason=live_trades_present`, so a skip that cost a full history fetch and withheld coverage read identically to one that cost an indexed `LIMIT 1` and did not. The obvious split is to name the NEW pre-fetch site, and that is the one not taken: `git grep` finds the string quoted as the measurement of record in three places (`work-inventory.md` T19 and #161, and D198 above), all citing counts of 159 / 162 / 161. Renaming the site those counts now come from would silently break every one of those greps for a later reader re-checking the numbers. The rare post-fetch race becomes `live_trades_arrived_during_fetch` instead, which is also the more informative of the two names, since that is the branch that suppresses coverage. 📌 **Reusable: before renaming a log string, grep the DOCS for it.** A log line quoted as evidence is an interface, and the site carrying the citations is not automatically the site that should keep the old name. | Yes. One string, and no test or script reads either one. |
| **D218** | **The two UI-scale gates were UPDATED to the new chart button size rather than treated as a regression.** Taken autonomously on 2026-08-13 after the operator asked for larger buttons. | `headless-uiscale.mjs` pins the rendered px at 90/100/110% and `uiScale.cssContract.test.ts` pins the stylesheet value; both carried `10` for `#chartctl button` and both failed on the resize. The judgement is about what each gate is FOR. Neither exists to freeze a design value: the first proves every member of the row scales by the same ratio (and keeps a control arm that re-pins `.tf button` to px and REQUIRES the assertion to fail), the second proves no px declaration escapes the scale. A deliberate resize breaches neither claim, so the numbers move and the reason is recorded at both sites. ⚠️ **The opposite reading is the trap worth naming**: read as "the size is 10", the operator's own instruction becomes a regression, and the honest-looking response is to refuse it or to add the selector to the exemption list, which is how a scale contract gets a hole punched in it for a cosmetic change. 📌 **A gate that fails on an intended change is telling you to update it, but only once you can say which of its claims the change does not violate.** | Yes. Both are one-line constants with the prior value named in the comment beside them. |

---

## Refuted, so it is not re-opened

A ruled-out cause is worth as much as a found one. Each of these was tested and died.

| Hypothesis | How it died |
|---|---|
| The chart's render path throttles updates | `scheduler.ts` is a plain rAF-coalesced dirty flag with no throttle; ticks bypass React state entirely |
| PRICE_TICK is gated on trades, so it is slow by design | `main.py:5797` publishes every `BBOEvent`; price rides the full BBO rate |
| The deployed frontend bundle is stale | `frontend/dist` (08-05 09:18) is newer than the newest `frontend/src` file (08-04 22:10) |
| The booksmart container is starved of NATS messages | In-container and fresh-container probes run concurrently gave identical near-zero counts. The variable was TIME, not location |
| The watchdog is dialling a stale IP | `timescaledb` really is at 172.18.0.9. The refusals were Postgres in WAL replay after the 14:32 restart |
| ES and NQ run GC's regime ladder | Probe error: `load_template()` parses, `apply_template()` mutates. Corrected: ES 9/9, NQ 9/9 moved windows |
| The `on_feed_gap` warm-up fix is not deployed | Present at `main.py:5266` in all three running containers |
| Feed gaps are starving the SVI tracker | `SVI feed gap` appears 0 / 2 / 0 times in container logs. The 2 hits on ES are the positive control proving the grep can match |
| The staleness arm dominates the SVI degrade | Refuted on all three: warm-up 11.4/22.8/37.0 vs age 6.4/11.1/3.2. Predicted the opposite |
| The tick tape is incomplete on ES/NQ but healthy on GC | **The control killed it.** GC 31.1%, NQ 28.0%, ES 25.0%. GC carries the alleged cause in the same measure, so it cannot explain the ordering |
| The missing tape is dropped at the DB writer | `ingest_loss_events` recorded 357 lost rows in 24h, only 3 of them trades, against 41,371 all-time |
| The COB card's missing rows mean stacking/pulling detection is broken | Producer is healthy and continuous: 46,158 rows all-time, GC 34.6/hr, newest minutes before the probe. The card cannot see them, it is not missing them |
| `UNKNOWN 0.00` is a frontend fallback for a missing regime | The frontend's fallback is `—` (`CobModule.tsx:20`). The wire carries the literal string `UNKNOWN` and the number `0.0` |
| The COB regime evaluator is broken or stuck | **The control killed it.** All three trackers warm at 17:38Z: GC `BREAKOUT_IMMINENT 1.00`, ES `UPTREND 0.94`, NQ `UPTREND 1.00` |
| GC's slow book cadence is just how the gate is designed | ~~ES runs at 10.43 frames/s against a designed 10/s, so the design is met on one product and missed 3.4x on GC. The gate is not the differentiator~~ 🔴 **Withdrawn 2026-08-13 (D213): 10.43 is above the 10.0 f/s cap at `heatmap.py:175` and so is not a capture rate.** Measured directly, cadence is ES 3.64 / NQ 4.90 / GC 3.03 f/s, a 1.6x spread rather than 3.4x, and no product meets the designed 10/s. The conclusion that the gate is not the differentiator still holds, but for the opposite reason: **every** product is far below design, not one on it and one missing |

---

## Probes, so the next session re-measures instead of re-arguing

All live under the session scratchpad. Each states its prediction in its own docstring **before** the
number, which is what makes the number a verdict.

| Probe | Answers |
|---|---|
| `probe_svi.py` | Degrade rate by row and by duration, pressure dispersions and correlation, regime distribution, warm-up run peaks |
| `probe_svi2.py` | Clock coverage, inter-update intervals, the staleness arm (**superseded by probe 3, see D169**) |
| `probe_svi3.py` | Exact gate reconstruction over a clean window, degrade decomposed by arm |
| `probe_svi4.py` | **The control.** Tick tape completeness against the independent bar yardstick, and the implied warm-up cost |
| `probe_svi6.py` | `ingest_loss_events`, schema-qualified, with an all-time capability check first |
| `probe_duty_cycle.py` | Tape duty cycle in 10s bins with a heartbeat control |
| `probe_cob.py` | Marker production rate and inter-arrival gaps; regime distribution. Answers "is it produced or is it displayed" |
| `probe_cob2.py` | **The control.** Transitions by `previous_regime`, so a high transition count cannot be mistaken for health |
| `probe_cob3.py` | Buffer state at recovery (`sample_count`, `window_fill_pct`) and measured frame cadence per product |

Run pattern, from the scratchpad directory:

```bash
docker exec -i booksmart-booksmart-1 python - < probe_svi4.py
```

`ingest_loss_events` lives in the **`booksmart_data`** schema, not on the default `search_path`, so a
bare `FROM ingest_loss_events` raises `UndefinedTableError` while `information_schema` still lists its
columns. Qualify it.

---

## Traps confirmed live this session

- **`docker compose logs` replays history from previous container runs.** Boot-scoped filtering on the
  log's own UTC timestamp is mandatory. A "fresh" window silently re-includes the incident.
- **`docker compose start` does not re-evaluate compose config.** Port mappings are baked at create
  time, which is why the `CADDY_DOMAIN` interpolation failure did not block `docker start`.
- **Heredocs into `docker exec` break on quoting here.** Write the probe to a file and redirect it.
- **Empty output is not a pass.** Every check whose PASS condition is empty output needs a positive
  control proving it can produce a hit. The `SVI feed gap` grep had one, 2 hits on ES. The boot-window
  timestamp grep did not, and its bounds are therefore unknown.
- **The product containers are `booksmart-booksmart-es-1` / `booksmart-booksmart-nq-1`**, not
  `booksmart-es-1` / `booksmart-nq-1`. The short names are accepted by `docker logs` and return an
  almost-empty stream rather than an error, so a grep over them reports **0 hits and looks like a
  finding**. It briefly read as "the regime evaluator never runs on ES or NQ", which is false. Always
  pair a per-container count with a span or a control.
- **`liquidity_dynamics` and `liquidity_regimes` live in `public`**, not `booksmart_data` like
  `ingest_loss_events`. The schema is not uniform across this database, so qualify from
  `information_schema.tables` rather than by analogy with the last table you queried.
- **One failed query aborts the whole connection.** Postgres puts the transaction in a failed state and
  every later statement returns `InFailedSQLTransactionError`, so a single wrong schema name reads as
  "all five probes failed". Use `isolation_level="AUTOCOMMIT"` on probe engines.
- **A high transition count can be a symptom, not health.** `liquidity_regimes` only writes on change,
  and every reset forces a change on recovery, so frequent transitions are consistent with a tracker
  that keeps restarting. Split by `previous_regime` before reading the count as good news.
