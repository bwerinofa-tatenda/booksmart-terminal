# Options page defects, diagnosis leg 1 (read-only)

## STATUS

- **STATUS:** COMPLETE. All eight items diagnosed. Nothing was changed; this leg is read-only.
- **LAST UPDATED:** 2026-09-18T15:59:27Z (`[DateTime]::UtcNow`, pasted)
- **COMMIT READ:** `4429b1e2eef4540c03cb5fda3263112d7400727d` (HEAD). The brief named `5341dcb1`;
  that is HEAD~1 and the only delta is `tasks/options-bugs-2026-09-18.md`, so no code differs.
- **PREFLIGHT (D484, three parts):** PASS.
  - Side effect: Bash wrote `probe-opts918-a7k3q9` to
    `<scratchpad>/bashprobe-opts918.txt`; PowerShell read that exact content back.
  - Impossible-empty stdout: `git rev-parse HEAD` -> `4429b1e2...`, `wc -l AGENTS.md` -> `1054`.
  - Cross-shell agreement: PowerShell `git rev-parse HEAD` returns the same sha.
  - Bash is therefore trusted this session; re-probe after any empty return from a command whose
    pass is also empty.
- **DONE:** all eight. Item 6 (tape dark) DEFECT GC-only, `nats_options_feed.py:284-291`. Item 7
  (0DTE regime) DEFECT design gap, `engine.py:897-899` + `expiration_ledger.py:257-266`. Item 2
  (GEX cadence) BY DESIGN, `engine.py:53`. Item 4 (P/C always 1) DEFECT GC-only, `engine.py:598`,
  **plus a universal OI SHIFT defect at `engine.py:1120` / `serializers.py:986` that halves the
  displayed hedging score on all three products**. Item 3 (1DTE Friday) DEFECT all products,
  `engine.py:1050-1059,1091`. Item 5 (zero gamma) DEFECT rendering, all products,
  `LadderBars.tsx:88-94` vs `:64-65`. Item 1 (UOA types) THREE defects, all products,
  `serializers.py:604` + `SKEW_SHIFT` never emitted + `detector.py:543-549`. Item 8 (clock)
  REFUTED by design (`Clocks.tsx:25-37`), but `format.ts:61-64` `fmtTs` pins no time zone.
- **IN PROGRESS:** nothing.
- **NEXT:** this leg is finished and applied nothing. The orchestrating session adjudicates the
  Summary table at the end of this file, then writes the fix plan (CONTRACT block, Premises table)
  and dispatches. Four calls come back to the operator before code is written, all flagged inline:
  item 7 (what a stale-OI 0DTE book should display), item 1 (delete or build `SKEW_SHIFT` and
  `ACCUMULATION`; whether `SHORT_DATED_OTM` gets a real severity ladder and on what axis), item 3
  (whether "1DTE" means next trading day everywhere, including the UOA chips), and item 4 (what
  P/C shows when call volume is zero).
- **OPEN:** nothing in this leg's scope. Item 6 is time-sensitive: GC re-discovery at roughly
  22:00Z is expected to self-heal the subscription, which would erase the evidence, so capture
  `docker logs booksmart-booksmart-1` around that window if the root cause needs re-confirming.
- **CARRIED FORWARD (relevant to later items, measured this leg):** the newest GC snapshot
  (2026-09-18 15:05:25Z) has `pc_ratio = 1` exactly, `gex_basis = oi`, `oi_coverage = 1`,
  `zero_gamma_strike = 4359.0882783450015`, `total_gex_oi = 140608104.09`,
  `gross_gex = 334896089.91`. All eleven expiry blocks carry `total_volume: 0`. Snapshot cadence is
  ~2/hour (`14:05`, `14:35`, `15:05`), which bears directly on item 2.

## Method notes

- Every claim is labelled **measured** (a command I ran, output pasted), **mechanism** (read off
  code at `file:line`), or **observed** (seen once, not controlled).
- An absence is never a finding on its own: each "nothing arrived" claim carries the control,
  meaning what the same query returns on a day the operator did not complain about.
- Host clock is UTC+2. Every timestamp here comes from Postgres `now()`, `docker inspect` or
  `[DateTime]::UtcNow`, pasted, never typed.

---

## Findings

### Item 6 - "The options tape has been dark for a long time today"

**Verdict: DEFECT. GC only. Confidence high.**

**Symptom.** GC option prints stop; header reads `UOA-8H 0`; newest UOA row `23:00:01` host-local.

**Root cause.** `NatsOptionsFeed._underlying_for_root`,
`src/booksmart/options/feeds/nats_options_feed.py:284-291`. For GC, a 5-char weekly root is
anchored to the settlement month by scanning **only the monthly roots present in
`self._expiry_by_root`**, which is seeded from the *current* discovery payload:

```python
monthly_after = [
    (exp, monthly_root)
    for monthly_root, exp in self._expiry_by_root.items()
    if len(monthly_root) == 4 and exp.date() >= expiry.date()
]
if monthly_after:
    return "GC" + min(monthly_after)[1][2:]
return self._calendar.get_front_month(expiry.date()).symbol
```

When the anchoring monthly is missing from that payload, every weekly silently re-anchors to the
*next* monthly instead of failing. Today the October monthly `OGV6` (expiry 2026-09-24) was absent
from discovery, so all eleven GC weeklies anchored to `OGX6` -> **`GCX6`**, and the bridge was told
to subscribe chains that do not settle into `GCX6`. There is no log line and no guard on this path.

**Why quotes survive but the tape dies (mechanism).** `nats_options_feed.py` defines
`_CHAIN_UPDATE_BITS = 1 | 2048` (LAST_TRADE | OPEN_INTEREST) for the per-underlying template-105
subscription, and `_SYMBOL_UPDATE_BITS = 2` (BBO) for the per-symbol one. Only the first carries the
wrong `underlying`. So a mis-anchor removes **trades and open interest** and leaves **bid/ask/IV**
flowing - which is exactly why the page still renders a GEX ladder while the tape is empty.

**Evidence (measured).**

`docker inspect` - the stack was stop/started this morning:

```
/booksmart-rithmic-bridge-1 created=2026-09-14T16:34:56Z started=2026-09-18T06:36:33Z restarts=0
/booksmart-booksmart-1      created=2026-09-14T16:34:57Z started=2026-09-18T06:37:37Z restarts=1
```

Bridge log, the same eleven near-dated expiries on two consecutive days:

```
2026-09-17T12:17:03Z  subscribe_options_by_underlying underlying=GCV6 expiration=20260918
2026-09-17T12:17:03Z  subscribe_options_by_underlying underlying=GCV6 expiration=20260921
2026-09-17T12:17:03Z  subscribe_options_by_underlying underlying=GCV6 expiration=20260922
2026-09-17T12:17:03Z  subscribe_options_by_underlying underlying=GCV6 expiration=20260923
2026-09-18T06:39:10Z  subscribe_options_by_underlying underlying=GCX6 expiration=20260918
2026-09-18T06:39:10Z  subscribe_options_by_underlying underlying=GCX6 expiration=20260921
2026-09-18T06:39:10Z  subscribe_options_by_underlying underlying=GCX6 expiration=20260922
2026-09-18T06:39:10Z  subscribe_options_by_underlying underlying=GCX6 expiration=20260923
```

Trade flow stops at the restart, and the `06:00` hour was healthy right up to it:

```
2026-09-18 05:00:00+00 | 154
2026-09-18 06:00:00+00 | 142     <- last row 06:35:14, bridge starts 06:36:33
(no further rows; now() = 2026-09-18 15:31:03+00)
```

Per-day GC option trades, with the subscription split that produced them - a dose-response, not a
coincidence:

| Day | GC roots subscribed | `public.options_trades` GC rows |
|---|---|---|
| 09-15 | GCX6 x26, GCV6 x8 | 7 |
| 09-16 | GCV6 x15, GCX6 x9 | 2561 |
| 09-17 | GCV6 x19, GCX6 x18 | 5183 |
| 09-18 | **GCX6 x11, GCV6 x0** | 633 (all before 06:35) |

**The control (an absence is not a finding).** Yesterday's GC snapshot at the same point in the
chain carried real volume and OI, and carried the 09-24 monthly that is gone today:

```
2026-09-17 19:30:56+00 | 2026-09-24T17:30:00+00 | n=200 | vol=5588 | oi=66038
2026-09-18 15:05:25+00 | (no 09-24 expiry at all) | every expiry vol=0, oi=0
```

ES on the same query today is healthy (`vol=482590, oi=380129` on its 0DTE), so this is not a
market-wide quiet Friday and not a DB-writer fault. The feed's own ledger agrees it sees nothing:
`baseline_unavailable_reason: "chain_volume_zero"` on all eleven blocks.

**Hypotheses ruled out.**

- *Persistence broke, data is arriving.* Refuted: the in-feed `expiration_ledger` itself reports
  `total_volume: 0` per block, so the feed never saw the prints.
- *Bridge or Rithmic is down.* Refuted: bridge healthy, heartbeats to 15:31:58Z, 208 option
  subscription acks today all `rp_code=0`, and ES/NQ option trades are landing this minute.
- *Rithmic rejected the subscriptions.* Refuted by those 208 `rp_code=0` acks - the wrong
  underlying is accepted silently, which is what makes this so quiet.
- *Market closed / weekend.* Refuted: `now()` is Friday 15:31Z, mid-RTH, and ES/NQ are flowing.
- *Quiet gold tape.* Refuted: quotes and IV are present on all 160 strikes per near expiry, so the
  instruments are live; only the trade/OI channel is empty.

**Products affected.** **GC only.** ES and NQ take the other branch at
`nats_options_feed.py:276-281`, `settlement_contract`, whose docstring at
`src/booksmart/products/base.py:457` says so outright: "Discovered via `getattr` by
`NatsOptionsFeed._underlying_for_root`; GC keeps its OG embed logic." That path reads the exchange
calendar, never the discovery payload, so it cannot drift this way.

**Why it recurs rather than being a one-off.** Discovery re-runs at ~22:00Z daily and on every
process start. Any run that returns an incomplete chain re-anchors the weeklies for the rest of that
cycle. 09-15 is the same failure at partial strength (8 of 34 roots correct -> 7 trades all day).
Today's discovery was the smallest of the week (`merged_count 6668, filtered_count 1084` against
`8126 / 1452` yesterday) and ran 2.5 minutes after bridge start while Rithmic was still churning
(`live_bar_forced_logout` at 06:39:17). **GC should self-heal at the ~22:00Z re-discovery**, which
is why this reads as intermittent rather than broken.

**Proposed change (coding call).** Do not derive GC's settlement month from the discovery payload.
Resolve a weekly's anchor from the exchange calendar / symbology, the way ES and NQ already do, and
make the missing-anchor case loud: if no monthly on/after the weekly's expiry is known, log at
warning with the root and expiry and skip the subscribe rather than substituting the next monthly.
Separately, treat a discovery payload materially smaller than the previous one as suspect and retry
rather than acting on it.

**Red test (at the seam the user observes).** Seed `_expiry_by_root` with weeklies expiring
2026-09-18/21/22/23 and a single monthly `OGX6` at 2026-10-27, with `OGV6` absent. Call the chain
subscribe path and capture the commands published to `rithmic.command`. Assert the command for the
2026-09-21 weekly carries `underlying == "GCV6"`. It must fail today with `"GCX6"`. Pin it on the
published command, not on `_underlying_for_root`, so the test survives that helper being renamed.

**Note for the operator, not part of this item.** Bin 2: the bridge is reachable and a re-discovery
would restore GC today, but issuing one is a production action and this leg is read-only.

---

### Item 7 - "Why does the 0DTE GEX regime show 0 today?"

**Verdict: DEFECT (design gap), amplified to saturation on GC by item 6. GC only today; the gap is
structural on all three. Confidence high.**

**Symptom.** 0DTE FOCUS shows `GEX REGIME -1.00`, `NEUTRAL MOMENTUM G 1.00`, and WALL GRAVITY,
ZERO GAMMA, PC TREND, OI SHIFT all `+0.00`; bars appear only on puts at 4575/4570/4550 with spot
4392.

**What the 0DTE bucket actually contains (measured).** From the GC snapshot at
`2026-09-18 15:35:25.940065+00`, `bucket_metrics->'0dte'`:

```
total_gex        = -959076.5999246946
gross_gex        =  959076.5999246946      <- identical, so the book is ONE-SIDED
top_5_gex        = 4575:-520992.58, 4550:-387413.04, 4570:-50670.98, 4235:0.0, 4240:0.0
call_wall_strike = 0.0        put_wall_strike = 4575.0
zero_gamma       = null       zero_gamma_status = "one_sided"
pc_ratio         = 1.0        total_call_volume = 0     total_put_volume = 0
quote_count      = 160
```

Three strikes carry the entire 0DTE book. Every other strike of the 160 is exactly zero.

**Root cause.** Every displayed number follows mechanically from that one-sided book, through
`OptionsEngine._compute_hedging_pressure`, `src/booksmart/options/engine.py:869-951`:

| Panel field | Code | Why it is what it is |
|---|---|---|
| `GEX REGIME -1.00` | `engine.py:897-899` | `regime_intensity = abs(total)/gross = 1.0` because the book is one-sided; `gex_sign = -1`; product `-1.0`. **Saturated, not informative.** |
| `MOMENTUM` | `engine.py:902-905` | `total_gex < 0`. |
| `WALL GRAVITY +0.00` | `engine.py:910`, `:926-927` | Guard `call_wall > 0 and put_wall > 0` fails - `call_wall_strike` is `0.0` because no call strike carries any GEX. |
| `ZERO GAMMA +0.00` | `engine.py:931-934` | `zero_gamma is None` (`zero_gamma_status: "one_sided"` - the cumulative profile never crosses), so the `else` branch zeroes it. |
| `PC TREND +0.00` | `engine.py:937` | `(1.0 - 1.0)/(1.0 + 1.0) = 0.0`. This is item 4's knock-on; see that item. |
| `OI SHIFT +0.00` | `engine.py:942`, docstring `:878-880` | **By design**: "None (buckets, standalone calls) yields a zero OI-shift term". Buckets never get an `oi_shift` pair. |
| `NEUTRAL` | `engine.py:945-951` | `0.35*0 + 0.25*0 + 0.25*0 + 0.15*0 = 0.0`; the regime score is explicitly unweighted. |

**The design gap, and it is the part worth fixing.** The same snapshot contains the system's own
verdict that this OI must not be used. `src/booksmart/options/expiration_ledger.py:257-258`:

```python
stale = expiration <= evaluation_date
withheld_reason = OPEN_INTEREST_WITHHELD_REASON if stale else oi_reason
```

so the 0DTE block is published with `total_open_interest: null` and
`open_interest_withheld_reason: "open_interest_structurally_stale_at_or_past_expiry"`, and the module
docstring at `:8-11` says such OI "is withheld rather than zeroed and is absent from both the output
and the arithmetic". **That withholding is confined to the ledger's own arithmetic.** The GEX path
never applies the test: with `gex_basis = "oi"` the engine computes the whole 0DTE book, the ladder
and the composite from exactly the OI the ledger just declared unusable. The page therefore renders
two contradictory statements about the same field, side by side, and the trader sees only the
confident one.

**Evidence and the control.** Same query, all three products, newest snapshot each, run atomically:

```
symbol |          fetched_at           |          keys           |  gex_reg  |     regime     |        tot         |       gross        |    zgs    |  cvol
ES     | 2026-09-18 14:18:20.991584+00 | all,0dte,weekly,monthly | -0.077221 | MOMENTUM       | -7693782903.82     | 99633348520.64     | ok        | 254271
GC     | 2026-09-18 15:35:25.940065+00 | all,0dte,weekly,monthly | -1.0      | MOMENTUM       | -959076.60         | 959076.60          | one_sided | 0
NQ     | 2026-09-18 13:28:19.962937+00 | all,0dte,weekly,monthly | 0.470266  | MEAN_REVERSION | 1241157850.75      | 2639269295.17      | ok        | 9203
```

ES and NQ 0DTE expire on the same date and are equally "structurally stale" by the ledger's test,
yet both read `zero_gamma_status: ok` and produce an unsaturated regime score, because their books
are broad and two-sided. So the staleness gap is real on all three; **only GC degenerates to
`-1.00`, and it does so because item 6 left it with no volume and no live OI.** GC's own
`total_call_volume = 0` against ES's 254,271 is the discriminator.

**Hypotheses ruled out.**

- *The 0DTE bucket is empty / missing.* Refuted: `quote_count = 160`, and `bucket_metrics` carries
  all four keys `all,0dte,weekly,monthly` on all three products.
- *A frontend rendering fault.* Refuted: every displayed value reproduces exactly from the persisted
  `bucket_metrics` through the engine formulas above. The frontend is faithful.
- *A clamp is flooring the score at -1.* Refuted: no clamp is reached. `regime_intensity` is
  `min(max(x,0),1)` of a ratio that is genuinely 1.0 because `abs(total) == gross` to the last
  decimal - the arithmetic signature of a one-sided book, not of a clamp.
- *Stale snapshot.* Refuted: the row is 15:35:25Z, and the screenshot's `SNAP AGE 19m` against a
  17:25:17 local (15:25:17Z) header matches the prior 15:05:25Z row.

**Products affected.** The saturated `-1.00` is **GC only, today**, and resolves when item 6 does.
The underlying gap - GEX computed on OI the ledger withholds - is **GC, ES and NQ**.

**Proposed change.** Two parts, and the second is a decision for the operator rather than a coding
call.

1. *Coding.* Make the GEX path read the same staleness test as the ledger. When a bucket's OI is
   withheld and no volume basis is available, the bucket has no measurable regime: emit the
   components as unavailable rather than as numbers, so a one-sided residue cannot present as a
   saturated `-1.00`.
2. *Product decision (operator).* What should 0DTE FOCUS show on an expiry whose OI is structurally
   stale and whose volume is zero? Options: (a) render the panel as `n/a` with the withheld reason,
   (b) fall back to the volume basis and show `n/a` only when volume is also zero, (c) keep showing
   the number but mark it degraded. This is text a trader reads and acts on, so it comes back to
   the operator.

**Red test (at the seam the user observes).** Build a 0DTE bucket whose only nonzero OI sits on
three put strikes far above spot, with zero volume and an expiry equal to the evaluation date. Assert
on the serialized bucket the frontend receives that `gex_regime_score` is **not** a finite saturated
score - it is absent or flagged unavailable. Today that assertion fails with `-1.0`. Pin it on the
serialized bucket, not on `_compute_hedging_pressure`, so the test survives that method moving.

---

### Item 2 - "Net GEX at the top barely changes. How often is it updated?"

**Verdict: BY DESIGN (a 30-minute throttle), not a defect. All three products. Confidence high.**

**Answer to the operator's question: every 30 minutes for GC, every 20 for ES, irregularly for NQ.**

**Mechanism.** `OptionsEngine.PIPELINE_INTERVAL_SEC = 30 * 60` (`src/booksmart/options/engine.py:53`),
gated by `_pipeline_due` (`engine.py:1258-1263`):

```python
def _pipeline_due(self, now: datetime) -> bool:
    if self._last_pipeline_run is None:
        return True
    elapsed = (now - self._last_pipeline_run).total_seconds()
    return elapsed >= self.PIPELINE_INTERVAL_SEC
```

The whole GEX / hedging / persist pipeline is throttled to that horizon however fast the chain
updates underneath it. The header cannot move more often than a snapshot lands, so the observed
staleness is the throttle, not a stuck value.

**Measured cadence, 48 h, gap histogram in minutes:**

```
 symbol | gap_min | count
 ES     |      20 |    87      <- 87 of 96 intervals
 ES     |      40 |     3
 GC     |      30 |    84      <- 84 of 89 intervals
 GC     |      60 |     1
 GC     |      90 |     2
 NQ     |      20 |     6
 NQ     |     360 |     1
 NQ     |    1047 |     1
 NQ     |    1060 |     1
```

GC sits on the 30-minute horizon exactly. ES lands on 20 because its CBOE feed polls every 10
minutes (`options/feeds/cboe_feed.py:88,102`, `factory.py:175` reading `spec.poll_minutes`) and the
first poll past the throttle wins, so the effective grid is the poll interval rounded up past 30 -
a detail worth knowing but not a defect. NQ's multi-hour gaps are `rth_only=True`: outside the poll
window it does not refresh at all.

**"Barely changes" is NOT the value being static (measured).** Over 24 h, successive net-GEX values
differ on **every single snapshot**:

```
 symbol | n  | d_gex | avg_gap_s |  avg_abs_delta | avg_pct_delta
 ES     | 47 |    47 |      1522 |  1521689628.0  |   79.71 %
 GC     | 44 |    44 |      1974 |    96811643.6  |   16.55 %
 NQ     |  4 |     4 |     21730 |   748619585.9  |   20.84 %
```

44 distinct values in 44 GC snapshots; the mean move is 16.6% of the prior value. The number is
lively - the operator is seeing it **sampled** every half hour. `SNAP AGE 19m` in the screenshot is
the throttle showing its own age, and it reconciles: the screenshot was taken at 15:25:17Z against
the 15:05:25Z snapshot.

**Hypotheses ruled out.**

- *An OI basis that only moves once a day.* Refuted by the 44-distinct-values measurement above.
  `gex_basis` is `oi`, but spot moves inside the GEX formula, so the total repriced every cycle.
- *A stale snapshot / dead writer.* Refuted: the newest GC row is 15:35:25Z, minutes before this
  query, and the 30-minute grid is unbroken for 84 of 89 intervals.
- *A frontend polling defect.* Refuted: the frontend cannot be staler than the data, and the
  persisted cadence already explains everything observed.

**Products affected.** All three, on different grids: GC 30 min, ES 20 min, NQ RTH-window only.

**Proposed change.** No coding fix is required for correctness. Two options, and choosing between
them is a decision about what the trader should see, so it comes back to the operator:

1. Leave the 30-minute horizon and make the staleness legible - the header already carries
   `SNAP AGE`; consider showing the delta since the previous snapshot so a half-hourly refresh reads
   as a sample rather than as a frozen number.
2. Shorten `PIPELINE_INTERVAL_SEC`. The cost is real: the pipeline is a full chain walk plus a
   zero-gamma profile per bucket, and `engine.py:52` calls the constant a throttle deliberately.
   Anything below the CBOE poll interval buys ES nothing.

**Red test.** Not applicable - nothing is broken. If option 2 is taken, pin the new interval at the
seam (`_pipeline_due` returns False at `interval - 1` seconds and True at `interval`).

---

### Item 4 - "P/C at the top is always 1"

**Verdict: DEFECT. GC only. The sentinel for "undefined" is the same value as "balanced".
Confidence high.** It also uncovered a **second, larger and universal defect** - see the OI SHIFT
sub-finding below, which is the part worth acting on first.

**Root cause (mechanism).** `src/booksmart/options/engine.py:598`:

```python
pc_ratio = total_put_volume / total_call_volume if total_call_volume > 0 else 1.0
```

When call volume is zero the ratio is undefined, and the code returns **1.0** - which is also
exactly what a perfectly balanced book returns. The trader cannot tell "no data" from "balanced".
Two more 1.0 defaults sit on the same path: `engine.py:442` (`"pc_ratio": 1.0` in the empty-snapshot
shape) and `engine.py:890` (`snapshot.get("pc_ratio", 1.0)`).

**Measured, 14 days, all three products.** The correlation is perfect and there are no exceptions:

```
 symbol | pc_is_one | cvol_zero | count
 ES     | f         | f         |   388
 GC     | f         | f         |   189
 GC     | t         | t         |   193
 NQ     | f         | f         |    70
```

`pc_ratio = 1` exactly **if and only if** `total_call_volume = 0`, 840 rows, zero counterexamples.
GC reads exactly 1.0 in **193 of 382 snapshots (50.5%)**; ES 0 of 388 and NQ 0 of 70 ever do. So the
operator's "always 1" is GC-specific and, at 50%, chronic rather than only today's outage.

**The control.** ES and NQ are the healthy case and they never produce the value: their P/C ranges
over 0.5993 to 1.7104 across 458 snapshots. A genuinely balanced book would land on 1.0000 by
coincidence at most rarely; GC lands there 193 times, which is the signature of a sentinel.

**Confirmed: PC TREND +0.00 is the same cause.** `engine.py:937` is
`pc_trend_score = (1.0 - pc_ratio) / (1.0 + pc_ratio)`, so `pc_ratio = 1.0` gives exactly 0.0. The
0.25-weighted PC TREND term is therefore silently dead on GC whenever call volume is zero. Measured
on `public.hedging_pressure` over 14 days: `pc_trend_score` is nonzero in 189 of 382 GC rows - the
same 189 that are not the sentinel - and in 388/388 ES and 70/70 NQ.

**REFUTED: OI SHIFT is NOT the same cause, and it is a bigger defect.**

The brief's hypothesis was that PC TREND and OI SHIFT share a cause. They do not. The OI SHIFT term
is **+0.00 on the dashboard for all three products, always**, for a completely different reason: the
panel is reading a recomputation that never receives the OI-shift input.

`engine.py:1118-1122` builds every bucket, `all` included, as:

```python
buckets[name] = {
    "snapshot": snapshot,
    "hedging": self._compute_hedging_pressure(snapshot),   # <- line 1120, no oi_shift
    "quote_count": len(subset),
}
```

and the docstring at `:1083-1087` records that the `all` view's hedging "is still computed here and
still WITHOUT `oi_shift`". `serialize_options_ladder` (`websocket/serializers.py:954-997`,
specifically `:986` `"hedging": _ladder_bucket_hedging(bucket.get("hedging") or {})`) then ships
**those** bucket dicts to the frontend. The real composite - the one that does get `oi_shift`, via
`_load_oi_shift` at `engine.py:199`/`:1374` into `_compute_hedging_pressure(snapshot, oi_shift)` at
`:1293` - is persisted to `public.hedging_pressure` and **never reaches the OPTIONS_LADDER payload**.

Measured, GC, matched pairs at identical timestamps (`b_` = bucket `all`, what the page shows;
`h_` = `public.hedging_pressure`, the real composite):

```
          fetched_at           | b_score | b_gex  | b_wall  |  b_zg  |  b_pc  |  b_oi  | h_score |  h_oi
 2026-09-18 15:35:25.940065+00 |  0.0381 | 0.4240 | -0.1584 | 0.3743 | 0.0000 | 0.0000 |  0.0849 | 0.3118
 2026-09-18 15:05:25.847438+00 |  0.0468 | 0.4199 | -0.1412 | 0.3850 | 0.0000 | 0.0000 |  0.0936 | 0.3118
 2026-09-18 14:35:25.755745+00 |  0.0805 | 0.4144 | -0.0732 | 0.4246 | 0.0000 | 0.0000 |  0.1276 | 0.3139
 2026-09-18 14:05:25.700266+00 |  0.0765 | 0.4390 | -0.1348 | 0.4947 | 0.0000 | 0.0000 |  0.1233 | 0.3118
```

The 15:05:25Z row **is the screenshot**: +0.42, -0.14, +0.38, +0.00, +0.00, to the displayed
precision. And the arithmetic closes exactly - the missing term is worth `0.15 * 0.3118 = 0.0468`,
and `0.0468 + 0.0468 = 0.0936`, the real score. **The dashboard is showing half the true hedging
score**, and it has been doing so for every product on every snapshot.

Over 14 days: `oi_shift_score` is 0.0000 in **all 840** `bucket_metrics->'all'->'hedging'` rows,
while `public.hedging_pressure` has it nonzero in **309/388 ES, 199/382 GC, 61/70 NQ**
(mean absolute 0.1959 / 0.1013 / 0.3409). The input data is healthy: `booksmart_data.oi_daily`
holds 224,180 rows over 41 days through 2026-09-17, and the two most recent observation dates
overlap on 129 near-spot symbols of which 97 changed OI.

Note the comment at `serializers.py:901-904`, which names `oi_shift_score` as an example of a score
that reaches the frontend "without a serializer change". It does reach the frontend. It arrives
as 0.0 every time, which is the worst of both.

**Products affected.** P/C sentinel: **GC only** (chronic; and total today because of item 6).
OI SHIFT: **GC, ES and NQ, every snapshot**.

**Proposed change.**

1. *Coding, P/C.* Return `None` rather than `1.0` when `total_call_volume == 0` at `engine.py:598`,
   and let the P/C readouts and `pc_trend_score` treat `None` as unavailable. The two other 1.0
   defaults (`:442`, `:890`) need the same treatment or they reintroduce it.
2. *Coding, OI SHIFT - and this is the higher-value fix.* Pass the real composite through to the
   `all` bucket, or hand `oi_shift` to `_compute_hedging_pressure` at `engine.py:1120` for the `all`
   view. Either restores a 0.15-weighted term that is currently dead on every product.
3. *Product decision (operator).* How should an unavailable P/C render - `--`, `n/a`, or the panel
   suppressed? That is text a trader reads, so it comes back to you.

**Red tests (at the seam the user observes).**

- P/C: build a chain with zero call volume and nonzero put volume; assert the serialized bucket's
  `pc_ratio` is not `1.0`. Today it fails with `1.0`.
- OI SHIFT: run one full pipeline with an `oi_shift` pair that scores nonzero, then assert the
  serialized `OPTIONS_LADDER` payload's `buckets.all.hedging.components.oi_shift_score` equals the
  value persisted to `public.hedging_pressure` for the same timestamp. Today it fails: 0.0 against
  0.3118. Pin it on the payload, not on `_compute_hedging_pressure`, so the test cannot be satisfied
  by the function that is already correct.

---

### Item 3 - "1DTE on a Friday must show next Monday's expiry"

**Verdict: DEFECT. All three products, every Friday. Confidence high.** Calendar days, not trading
days.

**Root cause (mechanism).** Two lines, both in `src/booksmart/options/engine.py`.

`_bucket_dte` (`engine.py:1050-1059`) is an explicit **calendar-date** diff:

```python
return (expiration.date() - ref.date()).days
```

and the bucket predicate (`engine.py:1091`) is an exact equality on it:

```python
"1dte": lambda q: self._bucket_dte(q.expiration, now) == 1,
```

On a Friday, `now + 1 day` is Saturday. No contract expires on a Saturday, so the subset is empty,
and `engine.py:1100-1101` **omits an empty bucket entirely**:

```python
if not subset:
    continue
```

so the `1dte` key is absent from `bucket_metrics` and from the `OPTIONS_LADDER` payload. The
docstring at `:1077-1078` states that an omitted bucket is the deliberate signal, which is correct
for 0DTE on a Sunday and wrong for 1DTE on a Friday: one means "no such expiry exists", the other
means "the arithmetic asked the wrong question".

**Measured, 14 days, `1dte` bucket presence by weekday.** The result is categorical:

```
 dow | symbol | n  | has_1dte | has_0dte
 Sun | ES     |  4 |        4 |        0
 Mon | ES     | 42 |       42 |       42
 Tue | ES     | 93 |       93 |       93
 Wed | ES     | 84 |       84 |       84
 Thu | ES     | 91 |       91 |       91
 Fri | ES     | 74 |        0 |       74
 Sun | GC     |  4 |        4 |        0
 Mon | GC     | 46 |       45 |       36
 Fri | GC     | 82 |        0 |       70
 Mon | NQ     | 11 |       11 |       11
 Fri | NQ     | 10 |        0 |       10
```

**0 of 166 Friday snapshots across all three products carry a `1dte` bucket**, against 4 of 4 on
Sunday and effectively 100% Monday to Thursday.

**The control is in the same table and it is what proves the mechanism.** Sunday has `has_1dte = 4/4`
and `has_0dte = 0/4`. Sunday+1 is Monday, a trading day, so 1DTE populates; nothing expires on a
Sunday, so 0DTE is correctly absent. That is exactly the behaviour a calendar-day diff produces, and
it rules out a data gap, a feed window or a weekend outage - the same snapshots that lack Friday's
1DTE carry Friday's 0DTE fine (70-74 of them).

**Hypotheses ruled out.**

- *No Monday expiry exists to show.* Refuted: Monday snapshots carry `0dte` (ES 42/42, NQ 11/11), so
  a Monday expiry is in the chain and is visible from Thursday as 1DTE - just not from Friday.
- *A frontend filter.* Refuted: the key is already absent in the persisted `bucket_metrics`, upstream
  of any rendering.
- *A GC weekly-root roll.* Refuted: the effect is identical on ES and NQ, which have no GC roots.

**Does an exchange calendar already exist to fix this properly?** Yes. `products.MarketHoursSpec` is
the project's session authority and `scripts/tape_coverage.py` already reads holiday-aware schedules
off it (`AGENTS.md`, absence bullet). So "next trading day" is available without a new dependency,
and a Monday holiday would correctly resolve to Tuesday.

**Sites that would need to change.** The fix is a redefinition of the 1DTE bucket from "calendar
day + 1" to "the next trading-day expiry", so every consumer of that definition moves together:

| Site | What it is |
|---|---|
| `src/booksmart/options/engine.py:1050-1059` | `_bucket_dte`, the calendar-date diff. Its docstring says the uoa `calendar_dte` helper "shares this exact calendar-diff logic", so that helper is a second site with the same bug. |
| `src/booksmart/options/engine.py:1091` | the `1dte` predicate, `== 1`. |
| `src/booksmart/options/engine.py:1100-1101` | empty-bucket omission - after the fix an empty `1dte` becomes genuinely meaningful again. |
| the uoa `calendar_dte` helper | named by the docstring above; carries the same arithmetic into the UOA DTE filter chips (`0`, `<=1`, `<=7`, `>7`) and the `0d`/`1d`/`7d` row labels. |
| `frontend/src/features/options/` | the `1d` tab label and the DTE chips - if 1DTE stops meaning "tomorrow" the label should say so. |

⚠️ **The labels are a product decision, not a coding one.** "1DTE" meaning "next trading-day expiry"
is arguably the right trader-facing definition, but it makes the label mildly untrue on a Friday
(three calendar days out). The options are (a) keep the label and change the meaning, (b) rename the
tab to NEXT, (c) keep calendar arithmetic and add a separate NEXT tab. That is text a trader reads,
so it comes back to the operator.

**Red test (at the seam the user observes).** Freeze `now` to a Friday, build a chain containing a
Monday expiry and no Saturday or Sunday expiry, run the bucket build, and assert the serialized
`OPTIONS_LADDER` payload **has** a `buckets["1dte"]` whose quotes are the Monday expiry. Today that
assertion fails: the key is absent. Add a Monday-holiday arm asserting it resolves to the Tuesday
expiry, and keep a Sunday arm asserting `0dte` stays absent, so the fix cannot be made by deleting
the omission rule.

---

### Item 5 - "Zero gamma in the GEX ladder and at the top are different"

**Verdict: DEFECT, and it is purely a rendering fault. All three products, every ladder with
unevenly spaced strikes. Confidence high - the arithmetic reproduces the screenshot to the pixel.**

**They are the same number.** There is no second computation to reconcile. The header reads
`live.ladder.buckets.all.zero_gamma` (`frontend/src/features/options/OptionsPage.tsx:47,51-56`) and
the ladder's ALL tab passes `bucket.zero_gamma` straight into the canvas
(`modules/GexLadderModule.tsx:62`). One value, 4359.0882783450015 on the 15:05Z GC snapshot. Only
the **position of the dotted line** disagrees with it.

**Root cause (mechanism).** `frontend/src/components/micro/LadderBars.tsx` draws the rows on an
**ordinal** axis and the marker on a **linear price** axis. Rows, `:64-65`:

```js
sorted.forEach((r, i) => {
  const y = i * rowH + rowH / 2;     // equal spacing, strike VALUE ignored
```

Marker, `:88-94`:

```js
const hi = first.strike;
const lo = last.strike;
const span = hi - lo || 1;
const yz = ((hi - ann.zeroGamma) / span) * (H - rowH) + rowH / 2;   // linear in PRICE
```

The two axes agree only at the endpoints. The strike list is deliberately non-contiguous - it is the
top rows by `|net GEX|` per side (`serializers.py:932-937`, `_LADDER_MAX_PER_SIDE`), not a uniform
ladder - so every interior row sits at the wrong price and the marker lands wherever the price
interpolation puts it.

**The arithmetic, against the screenshot (measured + mechanism).** Rows 4500, 4450, 4425, 4405,
4400, 4380, 4375, 4300, 4280, 4250; `height={220}` (`GexLadderModule.tsx:64`), so `n=10`,
`rowH=22`, row centres at `y = 22i + 11`:

| row | strike | y |
|---|---|---|
| 5 | 4380 | 121 |
| 6 | 4375 | 143 |
| 7 | 4300 | 165 |

Marker: `yz = ((4500 - 4359.0883) / 250) * (220 - 22) + 11 = 0.56365 * 198 + 11 = ` **122.6**.

122.6 is **1.6 px from the 4380 row** and 20.4 px from the 4375 row, so the line is drawn on 4380 -
exactly what the operator saw. The correct ordinal position, interpolating between the 4375 and 4300
rows where 4359.09 actually falls, is `143 + (15.9117/75)*22 = ` **147.7**, just below the 4375 row.
The error is 25 px on a 220 px canvas, and it points the trader at a strike 21 points away from the
real flip.

**Hypotheses ruled out.**

- *Different computation, header vs ladder.* Refuted by `OptionsPage.tsx:47` and
  `GexLadderModule.tsx:62` reading the same `buckets.all.zero_gamma` field.
- *Different DTE bucket.* Refuted: the header is hard-wired to `buckets.all` and the screenshot's
  ladder tab is ALL.
- *Different snapshot.* Refuted: both come from the same `live.ladder` object in one render.
- *Rounding in the label.* Refuted: 4359.1 and 4380 differ by 21 points, not by a rounding step.

**Control.** The same routine is correct when the strike list is evenly spaced - with a uniform
ladder the ordinal and price axes coincide, which is why this has survived: it is invisible on any
contiguous chain and wrong on every real one.

**Products affected.** All three. The defect is in a shared micro-component and depends only on the
strike spacing, not on the feed.

**Proposed change.** Place the marker on the same ordinal axis the rows use: find the two adjacent
sorted rows bracketing `zeroGamma` and interpolate between **their y positions**, falling back to
the nearest row's y when the value is outside the rendered range. That keeps the existing
out-of-range guard at `:95` meaningful.

**Red test (at the seam the user observes).** Render `LadderBars` with a deliberately non-uniform
strike list (4500, 4450, 4425, 4405, 4400, 4380, 4375, 4300, 4280, 4250), `zeroGamma=4359.09`,
`height=220`, and assert the drawn y is within half a row height of the position implied by the
**4375/4300** bracket (147.7), not of 4380's row (121). Today it fails at 122.6. Assert on the
computed y through the canvas mock rather than on a pixel diff, so the test survives a styling
change.

---

### Item 1 - "The only UOA event types seen are SPIKE and BLOCK. There are more types"

**Verdict: THREE separate defects, none of them calibration. All three products. Confidence high.**
The operator is right that there are more types; the reason only two labels appear is not that the
others fail to fire.

**(a) A third type IS firing and is displayed under the SPIKE label.**

`src/booksmart/websocket/serializers.py:601-606`:

```python
_UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
    "VOLUME_SPIKE": "SPIKE",
    "BLOCK_TRADE": "BLOCK",
    "SHORT_DATED_OTM": "SPIKE",          # <- collision
    "SKEW_SHIFT": "UNUSUAL_RATIO",
}
```

Two distinct backend types collapse onto one frontend label. Measured over 14 days
(`public.uoa_events`):

```
 underlying |   signal_type   | severity | count
 GC         | BLOCK_TRADE     | HIGH     |     2
 GC         | BLOCK_TRADE     | MEDIUM   |   251
 GC         | SHORT_DATED_OTM | HIGH     |     6
 GC         | SHORT_DATED_OTM | MEDIUM   |   622
 GC         | VOLUME_SPIKE    | EXTREME  |     5
 GC         | VOLUME_SPIKE    | HIGH     |    31
 GC         | VOLUME_SPIKE    | LOW      |   137
 GC         | VOLUME_SPIKE    | MEDIUM   |    60
 ES         | SHORT_DATED_OTM | MEDIUM   | 11650
 NQ         | SHORT_DATED_OTM | MEDIUM   |   823
```

`SHORT_DATED_OTM` is **628 of GC's 1,114 events (56%)** and the single most common type on ES. It is
the one that means speculative short-dated directional intent - `docs/specialists/options.md:189`
calls it exactly that - and the trader cannot see it, because it prints as SPIKE. **The screenshot
proves it**: the row `SPIKE 13/1 (281.0×) $2K` is, in the database,
`2026-09-17 16:24:19Z SHORT_DATED_OTM MEDIUM volume 13 oi 1 ratio 281.0 premium 1690`.

**(b) One of the four types has never fired, ever, and cannot.** `SKEW_SHIFT` is defined at
`options/uoa/types.py:16` and constructed **nowhere in `src/`** (repo-wide grep returns only the
enum member, two label maps, the serializer map and documentation). The all-time census confirms it
against the full table, not a window:

```
   signal_type   | count |              min              |              max
 BLOCK_TRADE     | 13212 | 2026-06-15 13:36:09.203153+00 | 2026-09-18 14:32:29.441457+00
 SHORT_DATED_OTM | 72183 | 2026-06-15 13:32:14.976991+00 | 2026-09-18 14:19:49.67361+00
 VOLUME_SPIKE    | 67001 | 2026-06-17 23:23:31.667549+00 | 2026-09-18 15:52:55.708935+00
```

Three rows, 152,396 events, three months. The reason is recorded in the code:
`options/uoa/snapshot_adapter.py:13` - "SKEW_SHIFT: Requires IV surface data not available from BBO
quotes" - and `docs/specialists/options.md:514` says the type "exists but no skew-surface"
computation does. So this is **by design and undeclared**, not a threshold out of reach. The
frontend's fourth label, `ACCUMULATION`, is worse: nothing maps to it at all
(`serializers.py:600`), so it is unreachable by construction.

**(c) The displayed numbers are not what they look like, and one is inverted.**

The row renders `{volume}/{open_interest} ({volume_oi_ratio}×)`
(`frontend/src/features/options/UoaFeed.tsx:44,56`). Those three numbers do not stand in the
relationship the format implies. `detector.py:543-549` (and identically `:475-481`):

```python
vol_oi_ratio = 0.0
if state:
    if state.open_interest > 0:
        vol_oi_ratio = state.session_volume / state.open_interest
```

`volume` on the event is the **single print's size** (`trade.size`); the ratio is **session volume**
over OI. So `13/1 (281.0×)` is a 13-lot print against OI 1 with 281 traded in the session - every
number correct, the juxtaposition misleading. Measured on the last 100 GC events: **56 of 100 have
`volume_oi_ratio != volume/open_interest`** (49 SHORT_DATED_OTM, 7 BLOCK_TRADE), plus 29 where OI is
zero.

And the zero case is the same inversion as item 4's P/C. When `open_interest == 0` the ratio is set
to **0.0**, the least-unusual value on the scale, for the **most** unusual condition there is -
volume trading against no open interest at all, which is pure new positioning. That is the
screenshot's `20/0 (0.0×)`. Measured over 14 days, `open_interest = 0` on **100% of ES (23,619 of
23,619) and 100% of NQ (2,827 of 2,827)** events and 35.7% of GC (397 of 1,112), so for the two
CBOE-fed products the volume/OI pair is structurally meaningless on every row.

**(d) "Every row MEDIUM" is real, and it follows from (a).** GC's 14-day severity split is MEDIUM
933 of 1,114 (83.8%). The ladder is not uniformly broken - `VOLUME_SPIKE` spreads across all four
levels (GC 137 LOW / 60 MEDIUM / 31 HIGH / 5 EXTREME) - but `SHORT_DATED_OTM` has only **two**
possible outcomes, `detector.py:551-555`:

```python
if trade.premium >= self._config.block.min_premium_usd:
    severity = Severity.HIGH
else:
    severity = Severity.MEDIUM
```

with the block premium gate at $150k, so it is MEDIUM in 622 of 628 GC events, 11,650 of 11,650 ES
and 823 of 823 NQ. Since that type is also the most common and is disguised as SPIKE, the visible
feed is dominated by a two-valued ladder pinned to its lower value. The one mechanism that would
have lifted it is dead for a documented reason: `calibration.py:37-38` - "volume_oi_ratio_threshold
is currently unused -- open interest is not populated on the live trade path" - which disables the
conviction bump at `detector.py:401-402`.

**Control.** `VOLUME_SPIKE` in the same table, same window, same severity column, spreads over all
four levels on all three products. So the severity machinery works and the degeneracy belongs to one
type's two-branch rule, not to the ladder.

**Products affected.** All three, on every point. (c) is worst on ES and NQ, where OI is zero 100%
of the time.

**Proposed change.**

1. *Coding.* Give `SHORT_DATED_OTM` its own frontend label instead of mapping it onto `SPIKE`
   (`serializers.py:604`). This is the single highest-value change in this item - it makes 56% of
   GC's feed legible.
2. *Coding.* Stop emitting `0.0` for an undefined ratio (`detector.py:396`, `:475`, `:543`); emit
   `None` and render it as unavailable, the same fix shape as item 4.
3. *Coding.* Either label the two numbers for what they are (print size, session volume, OI) or show
   the pair that actually divides. The current format asserts an arithmetic identity that holds in
   44 of 100 rows.
4. *Product decision (operator).* Two questions come back to you. First, `SKEW_SHIFT` and
   `ACCUMULATION`: delete the unreachable types, or build the IV-surface input that would make
   `SKEW_SHIFT` real? Second, should `SHORT_DATED_OTM`'s severity get a real ladder (it is currently
   premium-only, two-valued), and on what axis - premium, DTE, delta, or session volume vs ADV?
   Both are decisions about what the trader should see, not coding calls.

**Red tests (at the seam the user observes).**

- Type collision: serialize one `SHORT_DATED_OTM` event and one `VOLUME_SPIKE` event and assert the
  two payloads carry **different** `signal_type` values. Today both read `SPIKE`.
- Ratio inversion: build an event with `open_interest = 0` and `volume > 0`; assert the serialized
  `volume_oi_ratio` is not `0.0`. Today it fails.
- Severity ladder (only if the operator takes option 4): assert two `SHORT_DATED_OTM` events
  differing only in the chosen axis serialize to different severities. Today every sub-$150k event
  is MEDIUM regardless.

---

### Item 8 - candidate: "the header clock shows host local time labelled NY"

**Verdict: REFUTED for the clock (by design), CONFIRMED for the UOA row times (latent defect).**

**The clock is correct.** `frontend/src/shell/Clocks.tsx:25-37` pins the time zone explicitly:

```js
const TIME_FMT = new Intl.DateTimeFormat('en-GB', { timeZone: 'Africa/Harare', ... });
const DATE_FMT = new Intl.DateTimeFormat('en-GB', { timeZone: 'Africa/Harare', ... });
```

`Africa/Harare` is CAT, UTC+2 - the operator's own zone, chosen deliberately (the docstring cites
D20 and "§5 P3"). And the `· NY` suffix is **not a time-zone label**: it is the current killzone,
appended from `useMarketState` per operator ruling 2026-07-26 (`Clocks.tsx:8-13`,
`KZ_SHORT = {SYDNEY: 'SYD', ASIA: 'ASIA', LONDON: 'LDN', NEW_YORK: 'NY'}` at `:19-24`). The suffix
is omitted entirely when the market is closed (`:55`), and `Clocks.test.tsx:28,37` pin exactly this
("renders CAT HH:MM:SS as primary ... the old fixed NY clock is still gone"). So `17:25:17 /
18 September 2026 · NY` reads "17:25:17 CAT, in the NEW_YORK killzone", which at 11:25 ET is right.

**My candidate item 8 was a misreading. Nothing needs to change here.**

**But the second half of the question found something real.** UOA row times use
`frontend/src/products/format.ts:61-64`:

```js
export function fmtTs(epochSeconds: number | null | undefined): string {
  if (epochSeconds == null || !Number.isFinite(epochSeconds)) return EMDASH;
  return new Date(epochSeconds * 1000).toLocaleTimeString('en-GB', { hour12: false });
}
```

**No `timeZone` option**, so it renders in the *browser's* zone, whatever that happens to be. Every
other timestamp on the page pins one explicitly: `Clocks.tsx:26,33` and `intel/format.ts:3` and
`intel/SignalBoard.tsx:69,90` all pin `Africa/Harare`, and `components/SummaryStrip.tsx:8` pins
`America/New_York`. `fmtTs` is the only unpinned one.

**Measured, and it reproduces the screenshot.** GC's newest UOA event is
`2026-09-17 21:00:01+00`; the screenshot's newest row reads `23:00:01`. 21:00:01Z + 2 h = 23:00:01,
which is the host zone, reached by accident rather than by declaration. On the operator's machine it
coincides with the CAT clock so nothing looks wrong; on any other machine the UOA feed would drift
away from the header clock while every other timestamp on the page stayed put.

The project already knows this failure class and tests for it elsewhere:
`features/intel/SignalBoard.test.tsx:216-219` sets `process.env.TZ = 'America/New_York'` precisely to
catch a host-local timestamp. The UOA feed has no such test.

**Products affected.** All three; it is a shared formatter.

**Proposed change (coding).** Pin `fmtTs` to the same zone the clock uses, `Africa/Harare`, so the
UOA rows and the header clock cannot disagree.

**Red test (at the seam the user observes).** Set `process.env.TZ = 'America/New_York'`, render a
UOA row whose event time is `2026-09-17T21:00:01Z`, and assert the rendered text is `23:00:01`.
Today it renders `17:00:01`. That is the same arm shape `SignalBoard.test.tsx` already uses, so the
pattern is established here.

---

## Summary

| # | Symptom | Verdict | Root cause (`file:line`) | Products | Confidence |
|---|---|---|---|---|---|
| 6 | Options tape dark today | **DEFECT** | `options/feeds/nats_options_feed.py:284-291` - discovery dropped `OGV6`, so every GC weekly re-anchored to `GCX6`; wrong underlying rides only the trade/OI update bits, so quotes survived and prints died | GC | high |
| 7 | 0DTE GEX regime shows 0 | **DEFECT** (design gap) | `options/engine.py:897-899` saturates at -1.0 on a one-sided book, while `options/expiration_ledger.py:257-266` has already withheld that OI as structurally stale and the GEX path ignores the verdict | GC today; gap on all 3 | high |
| 2 | Net GEX barely changes | **BY DESIGN** | `options/engine.py:53` `PIPELINE_INTERVAL_SEC = 30*60`, gated at `:1258-1263`. Measured: GC 30 min (84/89), ES 20 min (87/96), NQ RTH-only. The value itself changes on every snapshot | all 3 | high |
| 4 | P/C always 1 | **DEFECT** | `options/engine.py:598` returns `1.0` when call volume is zero - the sentinel equals "balanced". Measured GC 193/382 snapshots, 100% correlated with zero call volume | GC | high |
| 4b | OI SHIFT always +0.00 (found while testing 4) | **DEFECT** | `options/engine.py:1120` computes every bucket's hedging without `oi_shift`, and `websocket/serializers.py:986` ships those buckets. **The page shows half the real hedging score** (0.0468 vs 0.0936) on all 840 snapshots measured | all 3 | high |
| 5 | Zero gamma differs, ladder vs header | **DEFECT** (rendering) | `components/micro/LadderBars.tsx:88-94` places the marker on a linear price axis while `:64-65` draws rows on an ordinal one. Reproduced: y=122.6 lands on the 4380 row; correct is 147.7, just below 4375 | all 3 | high |
| 1 | Only SPIKE and BLOCK | **3 DEFECTS** | `websocket/serializers.py:604` maps `SHORT_DATED_OTM`→`SPIKE` (56% of GC's feed hidden); `SKEW_SHIFT` constructed nowhere, 0 of 152,396 events ever; `uoa/detector.py:543-549` ratio is session-volume/OI but rendered beside the print size, and `0.0` when OI is zero | all 3 | high |
| 3 | 1DTE on Friday | **DEFECT** | `options/engine.py:1050-1059` calendar-day diff + `:1091` `== 1` → Saturday → empty → omitted at `:1100`. Measured: 0 of 166 Friday snapshots carry `1dte`; Sunday carries it 4/4 | all 3 | high |
| 8 | Header clock labelled NY | **REFUTED** for the clock (`shell/Clocks.tsx:25-37` pins CAT by design; `· NY` is the killzone). **CONFIRMED** for UOA row times: `products/format.ts:61-64` `fmtTs` pins no zone, the only unpinned timestamp on the page | all 3 | high |

**Ordering note for the fix plan.** Items 4b, 1(a) and 5 are the cheapest high-value changes: each is
one to a few lines and each restores information the trader is currently being denied without any
indication. Item 6 is time-sensitive but self-healing at the ~22:00Z re-discovery. Items 7, 1(b) and
3 carry product decisions that come back to the operator before code is written.
