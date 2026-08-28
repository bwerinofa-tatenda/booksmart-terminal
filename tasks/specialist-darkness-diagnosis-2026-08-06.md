# Why the specialists are dark, and why every brief says the same sentence

Diagnosis 2026-08-06. Two operator reports, one root cause. **Nothing was fixed** (project rule: no
autonomous bug fixes). This records the probes and their numbers so the next session re-measures
instead of re-arguing.

## Verdict

The specialists did not go dark when they went mechanical. **They have never been directional.** The
same rules ran in `mech_shadow` from 2026-07-19 and produced WAIT 96.5% of the time. Live `mech` mode
is ~24h old and has produced WAIT 100% of the time, which at that base rate is not a distinguishable
change.

The briefs are not separately broken. They faithfully render a directive whose regime is BALANCE in
96 to 100% of cycles.

## The probes

Direct `psql` is blocked, so all three run the app's own models inside the container:

```bash
docker compose -f docker-compose.yml --env-file .env.prod -p booksmart exec -T booksmart python - < <probe>.py
```

Sources: `staging_specialist_findings`, `staging_fusion_panels`, `staging_mech_directives`,
`regime_transitions`. Probes kept in the session scratchpad; each prints its own window bounds.

## Measured

**Pipeline is running.** 492 finding rows in 24h across all three products, every row
`provider=mech / model=mech-dimensions-v1`, latest `07:00:00Z`. Nothing is stalled.

**GC specialists, 24h (n=27 cycles each), degraded 45.1% overall:**

| key | deg | states | dominant failure_class |
|---|---|---|---|
| volume_profile | **100.0%** | BALANCE 27 | `developing_va_disabled` 27 |
| svi | 48.1% | NEUTRAL 21, DRIFT_SHORT 5, ABSORBING 1 | `stale_clock` 9, `warmup` 4 |
| cumulative_delta | 37.0% | BALANCED 21, DIVERGENT 5 | `reward_check_unavailable` 10 |
| large_trades | 33.3% | TWO_SIDED 14, NEUTRAL 13 | `absorption_at_levels_absent` 8 |
| liquidity | 25.9% | TWO_SIDED 13, BREAKOUT 8, CONTINUATION 6 | `book_regime_unknown` 7 |
| options | 25.9% | **BALANCE 27** | `no_own_input` 6 |

### ES and NQ specialist detail, added 2026-08-13 (T16)

This is the gap listed under "Not measured" below, now filled. Window: **7 days to
2026-08-13T05:25Z, 2,166 rows, 120 panels each on ES and NQ and 121 on GC.** GC is re-run on the
same window and the same query so the three are like for like; its 24h figures above are left as
written. Every row is still `provider=mech / model=mech-dimensions-v1`, so **no LLM leg ran on any
of the 2,166**, consistent with `AI_SPECIALIST_ENABLED=false` on all three containers.

**ESU6:CME, degraded 49.6% (357/720):**

| key | deg | states | dominant failure_class |
|---|---|---|---|
| volume_profile | **100.0%** | BALANCE 120 | `developing_va_disabled` 120 |
| svi | 70.0% | NEUTRAL 110, CHOPPY 6, DRIFT_SHORT 2 | `stale_clock` 45, `warmup` 39 |
| liquidity | 44.2% | TWO_SIDED 91, BREAKOUT 17, CONTINUATION 12 | `book_regime_unknown` 53 |
| options | 38.3% | BALANCE 107, CONTINUATION 13 | `no_own_input` 46 |
| cumulative_delta | 33.3% | BALANCED 120 | `reward_check_unavailable` 40 |
| large_trades | 11.7% | NEUTRAL 65, TWO_SIDED 54, ABSORBED 1 | `absorption_at_levels_absent` 13 |

**NQU6:CME, degraded 53.2% (383/720). The worst of the three, and it is options that makes it so:**

| key | deg | states | dominant failure_class |
|---|---|---|---|
| volume_profile | **100.0%** | BALANCE 120 | `developing_va_disabled` 120 |
| options | **71.7%** | BALANCE 111, CONTINUATION 9 | `no_own_input` **86** |
| svi | 55.0% | NEUTRAL 107, CHOPPY 6, DRIFT_SHORT 4 | `warmup` 43, `stale_clock` 23 |
| liquidity | 38.3% | TWO_SIDED 62, BREAKOUT 50, CONTINUATION 8 | `book_regime_unknown` 46 |
| cumulative_delta | 36.7% | BALANCED 120 | `reward_check_unavailable` 44 |
| large_trades | 17.5% | NEUTRAL 63, TWO_SIDED 57 | `absorption_at_levels_absent` 21 |

**GCZ6:COMEX on the same 7d window, as the control: degraded 43.1% (313/726).** `volume_profile`
100.0%, `svi` 45.5%, `cumulative_delta` 33.1%, `liquidity` 32.2%, `options` 29.8%,
`large_trades` 18.2%.

**Ranking: NQ 53.2% > ES 49.6% > GC 43.1%.** The `svi` column is the one cross-check available and
it lands where `work-inventory.md`'s A3 row independently measured it (ES 70.0 against 71.2, NQ 55.0
against 55.2, GC 45.5 against 46.4), which is what makes the rest of the table trustworthy.

**Two failure classes were then separated by SHAPE, because the count alone does not say which
mechanism produced it.** A gate that resets on process start makes a few long contiguous runs; an
input that is intermittently absent makes many short ones. Gaps-and-islands over `generated_at`:

| key / failure_class | | runs | total | longest | mean |
|---|---|---|---|---|---|
| liquidity / `book_regime_unknown` | ES | 27 | 53 | 12 | 2.0 |
| | GC | 24 | 39 | 6 | 1.6 |
| | NQ | 27 | 46 | 9 | 1.7 |
| options / `no_own_input` | ES | 25 | 46 | 9 | 1.8 |
| | GC | 18 | 26 | 6 | 1.4 |
| | NQ | **14** | **86** | **21** | **6.1** |

⚠️ **`book_regime_unknown` is NOT the T18 warm-up gate, on any product, and this refutes a
prediction made before the probe ran.** ES carries 3.5x GC's book-frame cadence (10.43/s against
2.95/s) and a 4.8-minute warm-up against GC's 17.0, so ES was predicted to degrade LESS than GC
here. It degrades MORE, 44.2% against 32.2%. The shape says why the cadence argument does not
apply: 120 panels over 7 days is a cycle roughly every **84 minutes**, so a 4.8-minute warm-up can
cover at most one cycle per restart, and 53 UNKNOWN cycles would need about 53 restarts. The runs
are short and scattered instead, so the gate is re-opening during normal running. **That points at
book-feed availability rather than at the 3000-frame threshold, and it is the ES/NQ gateway-outage
finding arriving on a second instrument.** → **T18**, whose two sub-items are both about the
threshold and neither about this.

🔴 **CORRECTED 2026-08-13 (D213). The refutation above stands, but the numbers it argues from do not,
and the cause it points at is wrong.** The cadence pair is unusable: `heatmap.py:175` caps capture at
**10.0 frames/s** (`_frame_interval_s = 0.1` from `indicators/liquidity/config.py:19`), so ES's
"10.43/s" is above the cap and cannot be a book-frame rate, and the 4.8-minute warm-up derived from
it is below the 5.00-minute physical floor for 3000 frames. Measured directly instead, restart to
first regime row: warm-up is **ES 13.7 / GC 16.5 / NQ 10.2 min** (medians, 25-26 clean observations
per product), implying **3.64 / 3.03 / 4.90 f/s**. So ES does not carry 3.5x GC's cadence; it carries
**1.2x**, and the prediction that ES should degrade less than GC never had the size it was given.

**The cause is process restart, not book-feed availability.** The clear-path enumeration in T18 was
missing one: `heatmap.py:78` constructs `LiquidityMarker` inside `LiquidityHeatmap.__init__`, so
every process start begins with `_current_regime = "UNKNOWN"` and an empty deque. Counted from
`system_metrics` over the same 7 days: **ES 27 restarts, GC 29, NQ 28**, about 4 per day per product.
**84 of 84** detected restarts are immediately followed by a recovery row at `sample_count` ~3000, and
70/81/82 % of all recoveries fall within 120 minutes of one. So "53 UNKNOWN cycles would need about
53 restarts" was the right shape of argument against a 4.8-minute warm-up, but against the real
13.7-minute warm-up and ~27 real restarts it no longer refutes the gate. The gate is the per-event
cost and the restart rate is the event count; **only the second one is 4 per day.**

🔴 **NQ options is a real product-coverage defect and it is the headline of this item.** The input
is absent on **86 of 120 cycles**, and unlike every other cell in the table it arrives in long
blocks: 14 runs, the longest 21 consecutive cycles, ~~which at ~84 minutes apiece is about **29
hours** of~~ **pinned to 2026-08-09T22:00:00.222Z to 2026-08-10T13:00:00.155Z, so 16.0 hours** of NQ
carrying no options input at all (the 84 min/cycle figure does not hold across the weekend gap). ES
is 46 in 25 short runs and GC 26 in 18, both the
scattered shape. `no_own_input` is deliberately distinct from `classifier_error` (council F19,
`mech_dimensions.py:1186-1191`), so this is a genuinely absent input, **not** a classifier crash
misreported as an empty market. **Surfaced, not patched**, per the no-autonomous-fix rule.

✅ **ROOTED 2026-08-13 (D210), and it now owns a register row, T20.** The absent key is
**`hedging_pressure`, not `options`**, which is why tracing the options feed came back clean:
`mech_dimensions.py:835-837` returns `None` unless `ctx["hedging_pressure"]` is a dict, filled as
`no_own_input` at `:1196-1198`, and `context_engine.py:216-217` assigns it unconditionally so a
`None` propagates. The source is `options/engine.py:101`, a per-process sticky field assigned only
at `:191` (poll path) and `:1234` (stream path), **never reset and never hydrated from
persistence** — cold at every process start, sticky forever after. The multiplier is
`products/nq.py:81` `rth_only=True`, gating `is_poll_window_open` (09:15 to 16:30 ET), so NQ cannot
repopulate until the next NDX RTH window while GC repopulates from the Rithmic stream and ES from a
near-24x5 poll window. **It is a cold start times an RTH gate, not a coverage defect**, and the
"product-coverage" framing above is wrong. Arithmetic closes on restarts: ES 46/24 = 1.9 lost each,
GC 25/17 = 1.5, NQ 87/13 = 6.7.

📌 **`volume_profile` still runs and still writes on all three.** 361 of the 2,166 rows are a
dimension that A4 (`72e5006`) removed from `_DIM_OF_KEY`, so it no longer votes. That is the
operator's scope ruling of 2026-08-12 working as intended, not drift; the failure class is
`developing_va_disabled` on every row, which matches `developing_va_enabled: false` in all three
templates. Worth knowing before anyone reads the 100% as a fault.

**GC directives, same 24h, 26 cycles:** `bias=NEUTRAL` 26/26, `conviction=WAIT` 26/26,
`regime=BALANCE` 26/26, `dimensions_aligned=0` 26/26. Only **13 of 26 fired any rule** (R6 x6, R3 x6,
R4 x1). The other 13 are not vetoes, they fell through to the BALANCE default.

**60-day control (this is the one that kills the "mech broke it" framing):**

```
mech_shadow   680 rows   656 WAIT (96.5%)   non-WAIT: MODERATE 11, WEAK 10, STRONG 3
mech           82 rows    82 WAIT (100.0%)  non-WAIT: NONE
shadow          6 rows     6 WAIT
```

`mech` began `2026-08-05T07:24:26Z`. P(0 non-WAIT in 82 | p=0.035) is about 0.054, so 100% vs 96.5%
is not evidence of a regression.

**Fusion flow vote, 905 rows / 60d:** `WARMING` 606, `INCONCLUSIVE` 269, **`COHERENT` 26 (2.9%)**,
`INTERNAL_DISAGREE` 4. Direction `NEUTRAL` in 879 (97.1%). Fusion still names a dominant side in 51%
of cycles (LONG 231, SHORT 232), so fusion is not the thing that is silent.

## Root cause

`_select_regime` (`ai/mech_directive.py:797`) has exactly three doors to a directional bias, and it is
only reached when no WAIT-class rule fired:

1. `REVERSAL_TOP` / `REVERSAL_BOTTOM` — needs `reversal_candidate`, which needs the price trend to
   OPPOSE the dominant side.
2. `CONTINUATION_UP` — needs `dominant == "LONG"` **and** `flow_agreement == "COHERENT"` **and**
   `svi_state in {"TRENDING_LONG", "DRIFT_LONG"}` **and** `not r3_raw`.
3. `CONTINUATION_DOWN` — the mirror.

Everything else returns `COILING` or `BALANCE`, both of which map to `bias=NEUTRAL` (`:663-668`), and
`bias=NEUTRAL` forces `n=0` at `:671` and therefore `conviction=WAIT` at `:672`.

**Three compounding reasons that almost never resolves:**

**1. The price trend can only VETO, never CONFIRM.** `trend_1h` / `trend_30m` enter only through
`pt_opposes` in the reversal gate. There is no rule anywhere that reads "price is TRENDING_UP and the
dominant side is LONG, therefore CONTINUATION_UP". Direction can only come from SVI flow state.

**2. Continuation ANDs two independently rare conditions.** `COHERENT` is 2.9% of cycles, and it is
additionally required that SVI reads TRENDING/DRIFT on the matching side.

**3. `_fstate` erases every degraded finding** (`:362-365` returns `None` when `f.degraded`). SVI is
degraded 48.1% of the time, and SVI is the only source of directional state, so on roughly half of all
cycles the continuation door is shut before any market condition is considered.

Two of the six dimensions cannot contribute direction at all in this window. `classify_volume_profile`
(`ai/mech_dimensions.py:1087`) has **no non-DEFER return path at all** and its own docstring says so
("There is no non-DEFER path"); both branches return `_defer`. Its 100% is by construction, not a
fault. `options` returned BALANCE on 27 of 27 cycles here, which is worth measuring over a longer
window before drawing a conclusion.

## The brief sentence

`ai/mech_directive.py:219`:

```python
"BALANCE": ("Directional evidence is unresolved and price remains balanced; stand "
            "aside until {invalidation} fires."),
```

It is the regime narrative for `regime=BALANCE`. Every brief says the same thing because every
directive carries the same regime. Fixing the brief text would be fixing the thermometer.

## The demonstrated contradiction (Asia session, 2026-08-06)

`regime_transitions` and the directive disagree in the same minute, on the same instrument:

```
00:44:03Z   30m   TRENDING_UP   ESCALATION   advisory=True
00:48:04Z   1h    DRIFT_UP      ONSET        advisory=True
00:57:04Z   15m   DRIFT_UP      ONSET        advisory=True
00:59:11Z   30m   TRENDING_UP   ESCALATION
01:00:00Z   DIRECTIVE  regime=BALANCE  conviction=WAIT
```

The advisories with `advisory_sent=True` are the Telegram messages the operator saw. This is reason
(1) above made concrete: the detector that fired those uses `classify_price_regime` on price returns,
and the directive cannot consume a price trend as confirmation.

## Brief cadence: never built, not shipped-shadow

The hourly cadence is `scheduler.add_cron_job(generate_hourly_brief, ..., minute=0,
job_id="hourly_market_brief")` at `main.py:4312`. Change-triggered briefs were **explicitly carved out
of Plan 2**, whose build sheet states in its own scope and hard-deferrals:

> **Scope:** ... NO cadence changes to briefs/signals.
> **Hard deferrals (never do):** ... no off-slot brief/signal triggering (**Plan 3 owns cadence**)

Plan 2 delivered the detector and its Watching advisories, which is what arrives in Telegram.
`RegimeTransition` is subscribed once (`main.py:4487`) and feeds the advisory, the
`regime_transitions` row and `orchestrator.note_regime_transition` (the TRANSITION_ALIGN score). **It
never touches the brief path.** No Plan 3 / cadence build sheet exists under `tasks/`. So there is no
shadow implementation to promote: it was not built.

## Ruled out

- **Pipeline stalled / specialists not running.** 492 rows in 24h, all three products, latest 07:00Z.
- **Deploy skew.** In-container `mech_dimensions.py` and `mech_directive.py` are byte-identical to the
  repo (md5 match both files).
- **Directive `dimensions_aligned=0` contradicting fusion's 1-2.** Not a defect. `:671` counts dims
  for the directive's OWN bias, which is NEUTRAL, so 0 is definitional.
- **`COHERENT` unreachable.** My first reading, and it was wrong. It occurs 26 times in 905 rows over
  60d. Rare, not impossible.

## Not measured

- Whether SVI `stale_clock` (9 of 27) is a real feed defect or expected during Asia hours.
- ~~ES / NQ specialist-level detail (directive level only: ES 96.2% WAIT, NQ 97.4% WAIT).~~
  ✅ **MEASURED 2026-08-13 (T16); the tables are in "Measured" above.** What it found that this
  document did not predict: NQ is the worst product (53.2%) and `options` is why, absent on 86 of
  120 cycles in blocks up to 21 cycles long. Still not measured, and it is the next question rather
  than this one: **why** the NQ options input goes away for ~29 hours at a time.
- Whether `options` is always BALANCE beyond this 24h window.

---

## Deploy check, 2026-08-28. Are the fixes live?

Operator question: "we did a sprint to fix the specialists being dark, was that
work deployed?" Answer measured, not inferred. **Yes, all of it is in the running
image, and the tape shows it working.** Numbers below are the probe output, kept
so the next session re-measures instead of re-arguing.

### The deploy state

| fact | value |
|---|---|
| running image, all four services | built `2026-08-27T22:24:48Z`, tagged `809841c8` |
| product containers created | `2026-08-27T22:25:02Z`; GC restarted `22:36:14Z` |
| commits since the build touching image paths | **4**, none of them specialist code |

Image paths derived from the `Dockerfile` rather than transcribed, per AGENTS.md:
`alembic alembic.ini config Dockerfile pyproject.toml scripts skills src`. The
four uncovered commits are `64b04b51`, `f6b77ef3`, `3d96a50f` (signals and
ledger) and `3f89faba` (`config/templates/gc-default.yaml`, on the live bind
mount; its mtime `22:29:59Z` precedes the GC container's `22:36:14Z` start, so
GC read it and it is live too).

**No deploy skew.** In-container `md5sum` of `ai/mech_dimensions.py`,
`ai/mech_directive.py` and `ai/specialists/fusion.py` equals the working tree
byte for byte. Do not compare against `git cat-file`: two of those three blobs
are stored CRLF and one LF, so a blob comparison returns two false mismatches.

Every fix from the sprint predates the build and is therefore live: `e0d56375`
and `da45b9fc` (the price trend gets a vote, 08-21), `3bfeceee` (developing value
area computed in production, 08-21), `aa45128a` (measured SVI neutral floor per
product, 08-24), `9650b037` (liquidity sweep list filtered, 08-25).

### What the tape says now

Degrade rate per specialist, 48h to `2026-08-28T04:00Z`, n=52 cycles per key per
product, against the 7-day table measured 2026-08-13 higher up this file:

| key | ES then | ES now | GC then | GC now | NQ then | NQ now |
|---|---:|---:|---:|---:|---:|---:|
| volume_profile | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 | 100.0 |
| svi | 70.0 | **59.6** | 45.5 | **21.2** | 55.0 | **26.9** |
| liquidity | 44.2 | **17.3** | 32.2 | **15.4** | 38.3 | **15.4** |
| options | 38.3 | **26.9** | 29.8 | **13.5** | 71.7 | **92.3** |
| cumulative_delta | 33.3 | **9.6** | 33.1 | **7.7** | 36.7 | **9.6** |
| large_trades | 11.7 | **5.8** | 18.2 | **15.4** | 17.5 | **1.9** |

Whole-panel, excluding `volume_profile` so the two windows compare like for like
(the 08-13 figures include it at 100%, which flatters nothing): ES 39.5% then
against 23.8% on 08-27, GC 31.7% against 12.6%, NQ 43.8% against 29.2%. Roughly
halved on all three.

**The directive is no longer stuck.** The 60-day control in this file read 82
`mech` rows, 82 WAIT, 0 non-WAIT. Daily non-WAIT since:

```
08-12  0/57   08-17  0/84   08-21   5/68   08-25   7/75
08-13  0/82   08-18 15/84   08-23   0/10   08-26  13/77
08-14  1/84   08-19  5/75   08-24   1/78   08-27  12/79
08-16  0/6    08-20  3/88                  08-28   4/15
```

⚠️ **The step is 2026-08-18, not the 08-21 trend-vote fix, so do not attribute it
to that commit.** What landed on 08-18 has not been identified and the series is
noisy (08-19 to 08-24 falls back to 1 to 7%), so the honest claim is that
directional regimes became reachable in the 08-18 window and now run 9 to 27%.
Live 48h split by product: ES 6 non-WAIT of 52, GC 12 of 52, NQ 5 of 52, in
`CONTINUATION_UP` and `CONTINUATION_DOWN` at WEAK and MODERATE.

### Two things still dark, and only one is a defect

📌 **`volume_profile` at 100% is BY DESIGN and the failure class has changed.**
The dominant class is now `developing_va_unimplemented` (149 of 156 rows in 48h),
not `developing_va_disabled` (7 rows, all in the minutes after a process start).
`developing_va_enabled: true` in all three templates in the repo and in the
container, so F8a shipped and the input is live; `classify_volume_profile`
(`ai/mech_dimensions.py:848-878`) still returns `_defer` on both paths because
**F8b, the rule itself, is not written**. The label is doing its job: it says a
missing rule rather than blaming a flag that is evidently on.

🔴 **NQ `options` went the wrong way: 71.7% to 92.3%, and the class changed from
`no_own_input` to `hedging_data_stale`.** The class change is `63370a2f` working
as designed (T20 / D210: the absent key is `hedging_pressure`, sticky per process
and gated by `products/nq.py` `rth_only=True`), so the read is now honest where it
used to be silent. The **level** is not explained by that, and this window carries
no weekend. Not chased in this turn; it is the live item on this file.

Also standing, and not a regression: `AI_SPECIALIST_ENABLED=false` in all three
product containers, so no LLM leg runs and every finding is
`provider=mech / model=mech-dimensions-v1`.

### The probes

```powershell
docker image inspect booksmart-booksmart --format '{{.Created}}'
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -c "<query>"
docker compose --env-file .env.prod -p booksmart exec -T booksmart `
  sh -c "md5sum /app/src/booksmart/ai/mech_dimensions.py"
```

Queries: degrade rate grouped by `instrument, specialist_key` over
`booksmart_data.staging_specialist_findings`; `failure_class` counts filtered to
`specialist_key='volume_profile'`; `conviction <> 'WAIT'` per day over
`booksmart_data.staging_mech_directives`.
