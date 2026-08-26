# Absorption/sweep offline replay harness

Sub-task of `tasks/absorption-sweep-fix-plan.md`. It exists to answer **DE-26** from stored history
instead of waiting on a deploy and a soak.

---

## STATUS

- **STATUS:** harness done; all three measured over 2 days; 10-day extraction running
- **LAST UPDATED:** 2026-08-26
- **DONE:**
  - `a2551993` spec (this file).
  - `584e5b84` `scripts/replay_absorption_offline.py` plus
    `tests/scripts/test_replay_absorption_offline.py`. Ruff clean uncached, full suite 6891 passed /
    27 skipped. Lookahead mutant (cursor allowed 1s past the trade) applied and killed by
    `test_quote_cursor_never_runs_ahead_of_the_trade`, restored from a scratchpad copy rather than
    `git checkout` because the fix was uncommitted.
  - Step 4 smoke: 30 RTH minutes of GCZ6, 6,986 trades / 150,864 quotes, four resolved candidates
    covering all four routes, byte-identical across two runs.
  - **Extraction cost control, measured not assumed.** The detector reads the mid only inside
    `on_trade`, so one quote per trade is exact rather than a downsample. A per-trade `LEFT JOIN
    LATERAL` returns 6,986 rows where the full stream returns 150,864, and the harness output off
    the two is **identical**. That is a 20x cheaper extraction with zero fidelity loss, and it is
    what makes a multi-day window affordable against a database that is mid-soak.
  - Front-month instruments carrying live tape. ⚠️ **Two counts appear in this file and they are
    different windows, so read the window rather than the number.** A first canvass returned `ESU6`
    3,442,577, `NQU6` 1,988,020 and `GCZ6` 652,665 without pinning its bounds. The extraction below
    is bounded at `2026-08-16T00:00Z` to `2026-08-26T00:00Z` and returns 3,387,585 / 1,935,527 /
    622,903, which are the counts every 10-day figure here is computed from.
### Results, 2026-08-16T00:00Z to 2026-08-26T00:00Z, `source='live'` (the 10-day run)

Tape starts at the Sunday reopen, `2026-08-16 22:05Z`, so this is one full trading week over nine
dates. ES pending; its extraction is still running.

| | GC (GCZ6) | NQ (NQU6) | ES (ESU6) |
|---|---|---|---|
| `break_band_ticks` | 40 | 95 | 13 |
| trades replayed | 622,903 | 1,935,527 | pending |
| resolved candidates | 389 | 466 | |
| peak p50 | 20.50 | 47.50 | |
| peak p75 | 31.00 | 68.50 | |
| peak p90 | 40.50 | 93.00 | |
| peak p95 | 41.50 | 96.00 | |
| peak p99 | 59.00 | 121.00 | |
| peak max | 71.50 | 147.50 | |
| peak mean | 22.56 | 50.52 | |
| **band against p90** | **1.2% below** | **2.2% above** | |
| **band's own percentile** | **p87.9** | **p90.6** | |
| peak cleared the band | 47 (12.08%) | 44 (9.44%) | |
| IMPACT / REJECTED | 21 / 24 | 16 / 17 | |
| HELD (upper bound) | 102 | 89 | |
| FIZZLE | 242 | 344 | |
| - `in-band-no-hold` | 204 | 150 | |
| - `mixed` | 36 | 191 | |
| - `mixed-break` | 2 | 3 | |
| total emissions | 147 | 122 | |

**Conservation checked before any percentile was read, and it is exact on both.** GC
`242 + 102 + 24 + 21 = 389`; NQ `344 + 89 + 17 + 16 = 466`. Fizzle reasons sum to the fizzle total on
both. `refill-fail`, `peak-excursion` and `no_mid` are all 0 on both, so limit 2 holds again and every
candidate had a mid.

⚠️ **THE 10-DAY RUN CHANGES THE NQ VERDICT, AND THIS IS WHY THE OPERATOR ASKED FOR IT.** Over two
days NQ's p90 was 76.0 against a band of 95, which read as 25% wide and made NQ the one product worth
retuning. Over ten days its p90 is **93.0**, and the band sits 2.2% above it. GC moves barely at all,
p90 41.0 to 40.5. **A band recommendation off the two-day window would have cut NQ's band by roughly a
quarter on a statistic that had not converged.**

### Results, 2026-08-24T00:00Z to 2026-08-26T00:00Z, `source='live'` (the earlier 2-day run)

| | GC (GCZ6) | NQ (NQU6) | ES (ESU6) |
|---|---|---|---|
| `break_band_ticks` | 40 | 95 | 13 |
| `hold_band_ticks` | 6 | 13 | 2 |
| trades replayed | 300,816 | 951,653 | 1,599,000 |
| resolved candidates | 210 | 232 | 349 |
| peak p50 | 23.0 | 37.0 | 8.0 |
| peak p90 | 41.0 | 76.0 | 15.0 |
| peak p95 | 43.0 | 95.5 | 20.0 |
| peak p99 | 59.5 | 101.5 | 36.0 |
| peak max | 71.5 | 147.5 | 63.0 |
| **band's own percentile** | **p81.4** | **p94.0** | **p83.1** |
| peak cleared the band | 39 (18.6%) | 14 (6.0%) | 59 (16.9%) |
| IMPACT / REJECTED | 19 / 17 | 5 / 8 | 7 / 5 |
| HELD (upper bound) | 50 | 51 | 22 |
| FIZZLE | 124 | 168 | 315 |
| total emissions | 86 | 64 | 34 |

⚠️ **The "band's own percentile" row was CORRECTED 2026-08-26.** It read `~p88 / ~p95 / ~p87`, read
off the quantile curve by interpolating between p75 and p90. The row directly below it gives the
exact answer from the count - the band's percentile is `1 - cleared share` - and the two disagreed by
six points on GC and four on ES. Interpolation on a discrete, tied distribution is an estimate where
an exact figure was already in the table. Use the count.

**DE-26 is REFUTED and my own prediction with it.** The spec predicted NQ's p99 below its 95-tick
band, so the sweep channel would be dark by construction. Measured p99 is **101.5** and the max is
**147.5 in two days**, which also contradicts the "62 ticks in 14 days" figure DE-26 rested on. NQ
emits: 5 IMPACT and 8 REJECTED over the window.

**CORRECTED 2026-08-26. This paragraph previously claimed "the emission arithmetic closes exactly",
on `cleared - mixed_break = emissions`, and recorded it as the harness's internal validation. It was
wrong.** It held on NQ (`14 - 1 = 13 = 5 + 8`) and was made to hold on GC only by adding a third
term, which was itself the warning. ES breaks it fourfold: 59 cleared, 12 emitted by those two
routes, `mixed-break` 25, and the gap is 47. The two quantities cannot be subtracted from each other,
and the reason is in the code that produces both: **`mixed-break` keys on the FINAL displacement**
(`detector.py:548-552`) **while "cleared the band" keys on the PEAK** (`:318-320`). A candidate that
leaves the band while two-sided and drifts back inside finalises as plain `mixed`, so it is a clearer
the subtraction never sees. ES has a 13-tick band against a p90 of 15, so that population is most of
its sample; GC and NQ carry wide bands against their tapes, so it was nearly empty there and two
nearly-empty samples read as a law. Full anatomy and the procedure it produced: `tasks/lessons.md`,
2026-08-26.

**What IS derivable, and this is the check to re-run.**

- **Conservation, and it is exact on all three.** Each candidate is popped exactly once
  (`detector.py:421`, `:619`, `:679`) and resolves to exactly one of emission or fizzle, so
  `resolved = emissions + fizzles`. GC `86 + 124 = 210`, NQ `64 + 168 = 232`, ES `34 + 315 = 349`.
  This is what "the harness loses nothing" actually means, and it is step 3's own stated verification.
- **HELD never clears the band.** `:492` requires `peak <= break_band_ticks` for HELD, so the HELD row
  and the cleared-the-band row are disjoint by construction.
- **`emissions <= peak-clearers` is OBSERVED at N=3, not an invariant.** It holds (13/14, 36/39,
  12/59) and it is tempting to derive it from `:318-321`, which updates the peak immediately before
  testing it. That covers only the `_scan_impact` path. `_finalize`'s safety net tests
  `abs(final_disp) > break_band` at `:459-463` and never touches the peak, and `on_trade` runs
  `_scan_deadlines` (`:174`) **before** `_scan_impact` (`:196`), so the mid that produces `final_disp`
  has not been folded into the peak yet. A candidate whose mid drifts past the band between its last
  scan and its resolving trade emits with a peak still inside the band. Do not write this one as a
  law.

**`refill-fail` is 0 on all three products, which confirms limit 2 empirically.** That branch needs a
non-None `refill_ratio`, and replay never has one, so it is unreachable here. HELD is therefore an
upper bound in every column; IMPACT and REJECTED are faithful.

- **NEXT:** background job `bab44urrn` is running the **10-day** extraction, on the operator's
  instruction of 2026-08-26 that two days is too thin to move a band on.
  - **Script:** `<scratchpad>/extract_10d.sh`, log `<scratchpad>/extract_10d.log`. Sequential by
    design: the DB is mid-soak, so at most one heavy query runs, smallest product first.
  - **Scope:** `GCZ6`, `NQU6`, `ESU6`, `source='live'`, `2026-08-16T00:00Z` to `2026-08-26T00:00Z`.
    Trades are extracted (done, exact against the pre-count: 622,903 / 1,935,527 / 3,387,585). The
    BBO side is 5,946,015 per-trade `LEFT JOIN LATERAL` probes, bounded by
    `SET statement_timeout='9000s'` and a 10-minute lookback each.
  - **Window coverage, measured before launching:** all three instruments start at
    `2026-08-16 22:05Z`, the Sunday CME reopen, so the window holds one full trading week and not ten
    24-hour days. Nine distinct dates per instrument.
  - **Writes:** `<scratchpad>/{gc,nq,es}_{trades,bbo}_10d.csv`, errors to the matching `.err`.
  - **Did it leave anything behind:** `tail -3 <scratchpad>/extract_10d.log` - each leg prints its own
    `rows=` and `err=`. `rows` must equal the trades count plus one for the header. A killed query
    leaves a SHORT file, not an absent one, so check the count rather than existence.
  - **Then:** `python scripts/replay_absorption_offline.py --product <p> --instrument <INST>
    --trades <scratchpad>/<p>_trades_10d.csv --bbo <scratchpad>/<p>_bbo_10d.csv` for each of the
    three, check conservation (`resolved = emissions + fizzles`) on each before reading any
    percentile, then write all three distributions into `docs/market-dynamics-ledger.md` and put the
    band recommendation to the operator.
- **DECIDED:**
  - Drive the **real** `AbsorptionDetector`, never a SQL re-implementation of candidate formation.
  - Run on the **host** against the current tree, not inside the container. The image is 11-12
    commits behind and `src/` is COPY'd, not mounted, so an in-container run would replay a stale
    detector.
  - Extract data with `psql \copy` to CSV under the scratchpad; the harness reads CSV, never the DB.
  - Stub the order book. The import is `TYPE_CHECKING`-only, so duck typing is safe.
- **OPEN:**
  - The break-band decision itself stays the operator's. This harness produces the distribution the
    decision needs; it does not change a band.

---

## The question

D392 set the break bands from **p90 of `greatest(high-open, open-low)` over active RTH minutes,
scaled by `sqrt(45/60)`**: ES 13, GC 40, NQ 95 ticks
(`config/templates/{es-draft,gc-default,nq-draft}.yaml`, the `break_band_ticks` line in each).

The gate those numbers land on is not an ambient range. `detector.py:321` is

```python
if abs(disp_ticks) > self.config.break_band_ticks:
```

where `disp_ticks` is one candidate's mid displacement **from its own anchor** (`:317`), over a
45-second confirmation window. Those are different statistics, and DE-26 is the claim that the second
is much smaller than the first, so much so that NQ's 95 exceeds its highest observed excursion (62
ticks in 14 days) and NQ's sweep channel is dark by construction.

**What the harness returns:** the distribution of `peak_displacement_ticks` over every resolved
candidate, per product, from stored history. That is the population a break band is a threshold on,
and it is the half that is censored today because the emitted half is selected by the very threshold
being calibrated.

## Why offline rather than the soak

The `_record_fizzle` INFO log (`96c6d106`) is the in-production instrument for the same question, and
it is correct, but it only starts producing in processes launched after a deploy. There is no deploy
coming. Stored history already holds everything the measurement needs, because peak excursion is a
function of the **mid** alone, and `public.bbo_quotes` has 260.6M rows of it.

`scripts/replay_emission_decision.py` is the wrong instrument here and should not be extended for it:
it replays stored `signals` rows, and the fizzle population is by definition what never became a
signal.

## What the harness must reproduce

Measured 2026-08-26 against the tree and the production DB.

| Fact | Where | Consequence for the harness |
|---|---|---|
| Candidate formation gates on volume alone: `acc.total_volume < self._effective_trigger()` | `detector.py:236` | The book is **not** needed to form candidates. Trades alone drive promotion. |
| `anchor_mid is None` makes a candidate skip the scan entirely | `detector.py:315` | The BBO stream is **load-bearing**, not a refinement. No mid, no peak, no emission. |
| `_get_mid_price` uses only `bbo.bid` and `bbo.ask`, and rejects `<= 0` | `detector.py:142-148` | The stub needs two floats per timestamp. Nothing else. |
| `OrderBook` is imported under `if TYPE_CHECKING` | `detector.py:42-43` | A duck-typed stub is safe at runtime; no subclassing, no import of the real book. |
| Exactly two book methods are ever called: `get_bbo()`, `get_level_volume(price, side_str)` | `detector.py:145`, `:153` | That is the whole interface to satisfy. |
| `get_level_volume` returns `0` for a level it cannot see | `order_book.py:409-411` | The stub returning 0 is what the real book does for an invisible level; it is not a lie. |
| `peak_displacement_ticks` is in the initial commit | `git log -S`, `a8bfc439` | The measurement does **not** depend on the undeployed `96c6d106`. |
| `trades.side` is a smallint: `1 = BUY`, `2 = SELL` | `nats_feed.py:103-104`; verified on GCZ6, 2 days live: 141,164 / 145,829 | Decode explicitly. Balanced counts confirm it is neither inverted nor degenerate. |
| `trades` carries `source` | `models.py:468-478` | Filter `source='live'`. The backfill writes synthetic rows. |
| `bbo_quotes` timestamp column is `ts`, not `time` | schema, 39 child tables | Both tables use `ts`. |

### The trap that would silently produce wrong numbers

`load_absorption_config(template, tick_size=...)` takes `tick_size` from the **ProductSpec**, never
from the template, and its own docstring says omitting it "keeps the GC default → byte-identical"
(`config.py:778-795`). GC is 0.10 and ES/NQ are 0.25. Omit the argument for NQ and every displacement
in the run is inflated 2.5x, which is exactly the direction that would make DE-26 look refuted.

**So the harness resolves the config through the product profile and asserts the tick size before
replaying anything.** An assertion, not a comment.

## Limits, recorded rather than discovered later

1. **Candidate formation is incomplete.** `public.trades` has permanent RTH holes (120-371 of 390 RTH
   minutes a day). The distribution survives that; a **count** would not. Report shape, never
   "N sweeps would have fired per day".
2. **The refill bucket cannot be rebuilt.** `bbo_quotes` holds top-of-book sizes only, not depth at
   the candidate's price, so `anchor_bid_volume`/`anchor_ask_volume` stay 0, `refill_ratio` stays
   `None` (`detector.py:485`), and `None` passes the HELD gate by default. IMPACT, REJECTED and RATIO
   replay faithfully; the refill half of HELD does not.
3. **This reconstructs what the detector WOULD have seen**, not what it did see. It is a
   counterfactual over stored inputs, and it should be labelled that way wherever its numbers land.
4. **The 10-minute lookback in the extraction does NOT bound how stale a replayed mid can be.**
   `_load_bbo` skips a row whose `bid`/`ask` came back NULL, which is what a trade with no quote in
   the preceding ten minutes produces. Skipping it leaves the book holding the previous non-null
   quote, which may be older still. That matches production, where the real book also holds its last
   BBO across a gap, so it is not a fidelity defect - but do not read the lookback as a freshness
   guarantee, because it is only a bound on the query's own work.
5. **The promotion trigger is ADAPTIVE, and the harness never resets it, so a multi-day replay is
   not a longer version of a one-day one.** `_effective_trigger` (`detector.py:155-161`) returns
   `max(trigger_volume, mean + sd_multiplier * std)` over a rolling 600-sample volume history once
   that history is warm, and the static `trigger_volume` while it is cold. Production calls
   `absorption.reset_session()` at three sites in `main.py` (`:2805`, `:4716`, `:6163`), which clears
   the history (`:823`); the harness calls it nowhere, so the history carries across every session
   boundary in the window. **The direction is knowable from `:160`: the warm trigger is a `max()`
   over the static one, so it is always the higher of the two.** Replay therefore runs a trigger at
   or above production's around each session open and forms **fewer** candidates there than
   production would. Two consequences, and the second matters to the band recommendation:
   - The 2-day and 10-day tables are **not nested samples**. The same trades in the overlapping days
     are evaluated against a different trigger, so a difference between the two columns is expected
     and is not drift.
   - Session opens are where the largest excursions live, so under-forming candidates there biases
     the measured tail **thin**. A band recommendation read off this distribution is therefore biased
     toward being too tight, not too loose. Say so wherever the recommendation lands.

## Steps

Each step names its own verification. Nothing is marked done without the check.

1. **Extract.** `psql \copy` two CSVs per instrument+window into the scratchpad: trades
   (`source='live'`) and bbo_quotes, both ordered by `ts`. Bind `statement_timeout` in the launching
   call, per `593088fa`; the soak is live and an unbounded aggregate on this DB has already cost one
   incident this sprint.
   *Verify:* row counts printed and non-zero; first and last `ts` inside the requested window.
2. **Stub + merge.** `_ReplayBook` with the two methods. Walk trades in order, advancing a BBO cursor
   to the newest quote at or before each trade's `ts`.
   *Verify:* a unit test that the cursor never advances past the trade timestamp, and that a trade
   before the first quote yields no mid (so the candidate is correctly skipped rather than anchored
   on a future quote).
3. **Drive the detector.** Resolve the real per-product config with the explicit `tick_size`
   assertion, wrap `_record_fizzle` and the three emit methods to capture
   `(reason, price, final_disp, peak, refill)`, and `await detector.on_trade(...)` per row.
   *Verify:* on a 30-minute GCZ6 window, candidates are formed and resolved, and the captured count
   equals fizzles + emissions with nothing lost.
4. **Smoke, then widen.** One 30-minute GCZ6 window end to end before any 14-day run.
   *Verify:* the percentile table prints; re-running the same window gives identical numbers
   (deterministic, per `diagnose` Phase 1).
5. **Report.** Percentiles of `peak_displacement_ticks` per product against that product's current
   band, plus the share of resolved candidates that clear it.
   *Verify:* the prediction is written down **before** the 14-day run, per the `diagnose` measurement
   branch. Predicted now: NQ's p99 sits below 95, GC's p90 sits near 40, ES's p90 sits near 13.

## Prediction, stated before the measurement

DE-26 is currently a hypothesis with one supporting number (NQ's 62-tick maximum over 14 days). If it
is right, the 14-day run shows NQ's entire peak-excursion distribution below its 95-tick band, so the
NQ sweep channel emits nothing whatever the flow does. If it is wrong, NQ shows a tail above 95 and
the band is merely strict.

Writing this down first is what makes the result a verdict rather than a confirmation.
