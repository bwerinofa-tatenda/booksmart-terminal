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
- ES / NQ specialist-level detail (directive level only: ES 96.2% WAIT, NQ 97.4% WAIT).
- Whether `options` is always BALANCE beyond this 24h window.
