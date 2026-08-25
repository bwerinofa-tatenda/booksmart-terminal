# Absorption / sweep emission-quality fix plan

```
STATUS: PLANNED — no phase started
LAST UPDATED: 2026-08-25
DONE:
  - Audit committed: docs/absorption-sweep-audit-2026-08-25.md + ledger 8.15 (05992566)
  - This plan written and committed
NEXT: Phase 0 — run P0.1 (forward-return validation SQL below) and paste the
  result table into this file under "P0.1 results"
DECIDED:
  - Fold calibration measurement into the plan as Phase 0 rather than a separate
    investigation round (operator ratified my recommendation, 2026-08-25)
  - Keep the RATIO path; do NOT reorder it ahead of IMPACT (see 2d — the
    recalibrated bands give it a real window; delete only if the Phase 4 soak
    shows it still dead)
  - Mixed-flow breaks emit NOTHING (fizzle with a counted reason), not a
    renamed neutral event — pending P0.1 confirmation that the class carries no
    predictive content; if P0.1 refutes that, revisit before Phase 2
OPEN:
  - Why refill_ratio is NULL in 63-74% of HELD emissions (2e is a mini-diagnosis,
    fix decided after its probe)
  - Final band percentile knob (proposed p90 peak / p75 final; Phase 3 applies
    the derived values, operator can veto on reading this plan)
```

**Problem (measured, 2026-08-25; full audit `docs/absorption-sweep-audit-2026-08-25.md`):**
ES sweeps are 19% one-sided (median volume-delta ratio 0.10) — mostly ambient churn labelled
as sweeps. Break bands sit inside sub-minute noise on all three products (bands 3/5/12 ticks
vs median 1-min ranges 8/22/50), so BROKEN is the default outcome by construction. The RATIO
path emitted twice in 10 days. The adaptive trigger floor barely engages. 23-34% of ES/NQ
sweeps arrive within 5s of the prior one. `_eval_sweep` (mech directive) and the AI context
consume all of it unfiltered.

**Completion criteria (binary, checked in Phase 4):**
1. Post-fix sweeps are >= 95% one-sided on every product (gate property).
2. Post-fix forward-return score of each surviving event class >= the best pre-fix class
   (P0.1 yardstick, same SQL).
3. No product's sweep channel goes fully dark for 3 consecutive RTH days (bands not
   over-widened; rollback knob below).
4. `python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests` green;
   every behaviour change red-first-committed and mutation-checked per `pin-the-defect`.

**Blast radius / process constraints:**
- Detection semantics on the live emission path -> per-phase review (`opus-phase-reviewer`),
  final council (`opus-reviewer`) at close.
- `config/templates/*.yaml` is the live bind mount: an Edit is inside the running containers
  instantly, cached until each process restarts. Run the mount ordering check (does the
  CURRENTLY DEPLOYED image work against the new file) before any template edit. Values-only
  edits to existing keys are safe; new keys must exist in the deployed dataclass first, so
  Phase 3 lands AFTER the Phase 1-2 image deploys, or in the same deploy.
- Code changes need an image rebuild + `scripts/deploy.ps1` (mine to run; classifier refusal
  is retryable, record attempt count). No schema change, no migration.
- Two sessions, one tree: commit path-scoped (`git commit -- <paths>`), red test committed
  alone first.

---

## Phase 0 — calibration measurements (no code changes)

### P0.1 Forward-return validation per event class

For each emitted event of the last 10 days, the signed forward displacement in the event's
direction at +1m / +5m / +15m, per product and class (sweep one_sided true/false, HELD,
REJECTED). BUY events score `close(t+k) - close(t)`, SELL events the negation, in ticks.

```sql
WITH ev AS (
  SELECT left(instrument,2) AS prod, "timestamp" AS ts, side,
         CASE WHEN one_sided THEN 'sweep_1s' ELSE 'sweep_mixed' END AS cls
  FROM public.sweep_events WHERE "timestamp" > now() - interval '10 days'
  UNION ALL
  SELECT left(instrument,2), "timestamp", side, outcome
  FROM public.absorption_events WHERE "timestamp" > now() - interval '10 days'
), scored AS (
  SELECT ev.prod, ev.cls, k.mins,
    (CASE WHEN ev.side='BUY' THEN 1 ELSE -1 END)
      * (b2.close - b1.close)
      / CASE WHEN ev.prod='GC' THEN 0.10 ELSE 0.25 END AS fwd_ticks
  FROM ev
  CROSS JOIN (VALUES (1),(5),(15)) AS k(mins)
  JOIN public.minute_bars b1
    ON left(b1.instrument,2)=ev.prod AND b1."timestamp"=date_trunc('minute', ev.ts)
  JOIN public.minute_bars b2
    ON left(b2.instrument,2)=ev.prod
   AND b2."timestamp"=date_trunc('minute', ev.ts) + make_interval(mins => k.mins)
)
SELECT prod, cls, mins, count(*) AS n,
  round(avg(fwd_ticks)::numeric,2) AS mean_fwd_t,
  percentile_cont(0.5) WITHIN GROUP (ORDER BY fwd_ticks) AS med_fwd_t,
  round(avg(CASE WHEN fwd_ticks > 0 THEN 1 ELSE 0 END)::numeric,2) AS pct_continuation
FROM scored GROUP BY 1,2,3 ORDER BY 1,2,3;
```

Predictions (stated before running): ES `sweep_mixed` mean ~0 with continuation ~0.50 at
every horizon; GC `sweep_1s` positive continuation. For HELD/REJECTED the trade-relevant
reading is the REVERSAL rate (an absorption HELD predicts the aggressor fails), so
`pct_continuation` well below 0.50 is the "signal" outcome for those classes.

Consumed by: DECIDED item on mixed-flow emission (confirm/refute), 2e's disposition of
REJECTED, and completion criterion 2's yardstick. Caveats: minute-close granularity, event
timestamps cluster (bursts share forward windows — effective n is below the row count), and
`minute_bars` mixes live and history sources (fine: OHLC provenance does not matter here).

**P0.1 results:** (paste table + 3-sentence reading here)

### P0.2 Ambient 45s displacement distribution -> band values

The detector breaks on peak mid excursion from anchor within a 45s window; `minute_bars`
high-low on active minutes is the closest stored analog for peak, |close-open| for final.
Active minutes only, because candidates open where volume clusters:

```sql
WITH act AS (
  SELECT left(instrument,2) AS prod,
    (high-low)/CASE WHEN left(instrument,2)='GC' THEN 0.10 ELSE 0.25 END AS peak_t,
    abs(close-open)/CASE WHEN left(instrument,2)='GC' THEN 0.10 ELSE 0.25 END AS final_t,
    volume,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY volume)
      OVER (PARTITION BY left(instrument,2)) AS med_vol  -- if unsupported, two-step CTE
  FROM public.minute_bars
  WHERE "timestamp" > now() - interval '14 days'
    AND ("timestamp" AT TIME ZONE 'America/New_York')::time BETWEEN '09:30' AND '16:00'
)
SELECT prod,
  percentile_cont(0.75) WITHIN GROUP (ORDER BY peak_t)  AS p75_peak,
  percentile_cont(0.90) WITHIN GROUP (ORDER BY peak_t)  AS p90_peak,
  percentile_cont(0.75) WITHIN GROUP (ORDER BY final_t) AS p75_final,
  percentile_cont(0.90) WITHIN GROUP (ORDER BY final_t) AS p90_final
FROM act WHERE volume >= med_vol GROUP BY prod;
```

Band rule (the knob, proposed): `break_band_ticks = p90_peak` on active minutes (ordinary
vibration crosses it ~10% of windows, so a break is a statement), `hold_band_ticks =
p75_final` capped below break. Round to whole ticks. Note 1-min slightly overstates a 45s
window (~sqrt(45/60) = 0.87 scaling if it matters); apply the scaling, note it in the
derivation comment. Rough expectation: GC break moves 5t -> ~30t, ES 3t -> ~10t, NQ 12t ->
~60t — an order-of-magnitude regime change in what "BROKEN" means, which is the point.

**P0.2 results + derived per-product values:** (paste here; these parameterize Phase 3)

---

## Phase 1 — protect the mech path (`signals/bias_tracker.py`)

`_eval_sweep` additionally requires `sw.get("one_sided") is True`. Trigger tokens carry no
direction, so no side match is possible; one-sidedness is the available quality gate.

- Pre-step: verify `one_sided` survives the context adapter into `ctx['absorption_sweeps']`
  entries (producer `detector.get_recent_sweeps` includes it; confirm `registry.py:261` and
  the mech_inputs reconstruction pass it through — grep, then a test asserting the field is
  present in the dict the evaluator sees).
- Red first: a test where a mixed-flow sweep at the trigger price currently fires the
  trigger; commit red, then the filter, then mutate (drop the filter) and confirm the new
  test is the one that fails.
- Independent value: protects live signals even before the detector changes deploy.

## Phase 2 — detector gates (`indicators/absorption/detector.py`)

Ordered within the phase; each item red-first, own commit pair.

- **2a One-sidedness gate on sweep emission.** In `_scan_impact` AND the `_finalize` safety
  net: a favourable break emits IMPACT only when the candidate meets
  `min_one_sided_ratio`; an adverse mixed break emits nothing — fizzle with new counted
  reason `"mixed-break"` in `_record_fizzle` (observability for what used to be the legacy
  branch). Favourable MIXED break likewise emits nothing (same reason). REJECTED unchanged
  (already one-sided-gated). Contingent on P0.1 not refuting the DECIDED item.
- **2b Tick-band cooldown.** On emission, cool every level within `hold_band_ticks` of the
  emitted level (no new config field: the hold band is already "same level" distance).
  Implementation: keep `_cooldowns` per level but write the band's levels, or store
  (price, until) spans and test membership — pick whichever stays simplest under test.
- **2c Volume-history hygiene.** Append stale-accumulator and retired-window totals only
  when `total >= 0.10 * trigger_volume` (manual floor, not effective). Promoted-candidate
  totals keep appending unconditionally (they inform the mean without the selection-bias
  ratchet that candidate-only history would cause). The 0.10 is a judgement knob — flag it
  to the phase reviewer.
- **2d RATIO path: keep, unchanged.** Currently dead because hold-to-break is 1-2 ticks and
  IMPACT preempts. Phase 3's wider bands open a real (hold, break] window in which
  `_check_ratio_exit` can finally speak. Re-measure in Phase 4; delete then if still <1% of
  emissions, as its own decision row.
- **2e Refill NULL diagnosis (mini-diagnose, Phase 1 probe before any theory).** Probe: in a
  replay or synthetic run, log `[DBG-rf25]` at anchor capture and finalize with the
  `get_level_volume` inputs/outputs; count NULL causes (level outside tracked book depth vs
  book not ready vs price no longer in book). Then decide: if NULLs are structural (depth
  window), keep pass-by-default but it is now measured; if they are a fixable read, fix it.
  Remove the tagged logs before close.

## Phase 3 — band recalibration (`config/templates/*.yaml`, live bind mount)

- Apply P0.2-derived `break_band_ticks` / `hold_band_ticks` to `es-draft.yaml` and
  `nq-draft.yaml` (keys exist); ADD both keys to `gc-default.yaml` (currently code defaults
  5/3). Derivation comment on each line in the template's existing `[basis; label]` style,
  citing P0.2 and this plan.
- `tests/fixtures/golden_config_gc.json` pins gc-default: update the fixture in the same
  commit (this is the fixture doing its job, not a test being silenced).
- Ordering check before the Edit: keys already read by the deployed image's dataclass, so a
  values-only change is restart-safe for ES/NQ; the GC key ADDITION is also safe (loader
  reads known dataclass fields; unknown-key behaviour already tolerated by the profile
  loader — verify with one grep before editing, and run the mount inspect command).
- Timing: edit templates immediately before the Phase 2 deploy so one restart picks up code
  and bands together; live processes keep old values until that restart (expected, say so
  in the deploy note).

## Phase 4 — deploy, soak, verify

- Deploy via `scripts/deploy.ps1` (record attempt count if refused). Confirm which side of
  the rebuild we are on: `docker image inspect booksmart-booksmart --format '{{.Created}}'`.
- Soak 3-5 RTH days, then re-run audit Probe 2 (quality stats) and P0.1 (same SQL, post-fix
  window) against the four completion criteria.
- Rollback knob: if a product's sweep channel is dark 3 consecutive RTH days, drop that
  product's band percentile p90 -> p80 (template edit, live on next restart) — one knob, not
  a redesign.
- Close: `trace-to-request`, council review (`opus-reviewer`, high blast radius close),
  `Dnnn` rows for the calls taken (mixed-flow drop, band rule + percentile, 2c knob, RATIO
  disposition), ledger entry if P0.1 yields a market fact (it will: continuation rates per
  event class are tape doctrine).
