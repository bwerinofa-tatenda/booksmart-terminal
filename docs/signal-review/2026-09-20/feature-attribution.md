# Feature attribution: where the wrongness enters

Measurement leg, 2026-09-21. Population: the 125 constructed signals with `generated_at >= 2026-09-01T00:00Z`,
joined to the state the pipeline held at decision time. Era boundary is the deploy at `2026-09-14T16:35Z`. Every
rate carries its n and a binomial SE; a cell with n < 5 prints `n<5` and is not a finding. This leg measures and
recommends nothing. Scripts and raw tables: `tasks/signal-diagnosis-2026-09-20/`; `scores-b.json` here.

## Base rates

| outcome | n | rate | SE | | split | n | T1 | SE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| stop before T1 | 74/125 | 0.592 | 0.044 | | era pre | 95 | 0.400 | 0.050 |
| T1 first | 51/125 | 0.408 | 0.044 | | era post | 30 | 0.433 | 0.090 |
| T2 first | 36/125 | 0.288 | 0.041 | | GC | 42 | 0.500 | 0.077 |
| T3 first | 28/125 | 0.224 | 0.037 | | ES | 24 | 0.458 | 0.102 |
| | | | | | NQ | 59 | 0.322 | 0.061 |

GC against NQ is a two-proportion z of +1.80: the largest structural contrast in the data, not significant alone.

## 1. How a side, a tier and a geometry are decided

Every input is MECHANICAL. No LLM output reached the decision path in this window: all 5,352 rows in
`staging_specialist_findings` since 2026-09-01 carry `provider='mech', model='mech-dimensions-v1'` (one group,
zero LLM rows), and all three containers run `AI_SPECIALIST_ENABLED=false`, `AI_BRIEF_MODE=mech`.

| step | site and rule |
| --- | --- |
| panel source | `ai/orchestrator.py` picks `_build_mech_panel` over `SpecialistRuntime.generate_panel` on `AI_SPECIALIST_ENABLED` (config, not tape) |
| dimension states | `ai/mech_dimensions.py:1041` `classify_panel_findings`; `:197` svi, `:571` liquidity, `:953` volume_profile - indicator state off the tape |
| side tallies | `ai/specialists/fusion.py:172-193` `long_alignment_score` vs `short_alignment_score`; `dominant_side` is whichever is larger, else TIE/NONE |
| directive inputs | `ai/mech_inputs.py:89` binds `dominant_side` to `fusion.dominant_side`, `findings` to `panel.findings[key]` |
| degraded collapse | `ai/mech_directive.py:390` `_fstate` returns `None` when a finding is absent OR degraded, so the two are indistinguishable at every rule site |
| conflict rules | R1-R8 over `_fstate`; R1/R2/R3/R4/R6/R8 force `regime=BALANCE`, R5 and R7 only move the score |
| regime, side | `mech_directive.py:876-915` `_select_regime`: reversal, then continuation (needs `dominant` AND `flow_agreement=COHERENT` AND a non-degraded svi TRENDING/DRIFT in that direction), then COILING, then BALANCE. `:723-728` CONTINUATION_UP / REVERSAL_BOTTOM to LONG, CONTINUATION_DOWN / REVERSAL_TOP to SHORT, else NEUTRAL |
| conviction, p | `:731-739` n aligned: 3+ STRONG, 2 MODERATE, else WEAK. `:757-766` `primary_p` base .65/.55/.40, +.05 COHERENT, +.05 if n>=4, -.05 on R5 or R7, clamped [0.30, 0.75] |
| score, tier | `signals/emission.py:346` `e1 = w_dim*(aligned-opposed)`; `:427` E3 from directive bias and conviction; `:441` E4 declared tier; `:447` P1 veto and opposed count; `:457` P2 entry/stop/T1 ratio; `:471` TRANSITION_ALIGN onset; `:478` their sum; then `_tier_for_net` against 2.5 / 4.0 / 6.5 and `_min_tier` with `_clamp_cap(aligned)` |
| stop, targets | `ai/orchestrator.py:3854` `_recipe_stops` returns `required_stop` of EVERY offered menu candidate on that side; `:3926` passes them on; `signals/geometry.py:412-418` sorts nearest-to-entry first; `:521-531` takes the first inside the tier cap, else `viable[0]`, the tightest; `:441-459` targets are 1R/2R/3R of that distance, T1 floored at `min_t1_ticks` |

**What decides LONG versus SHORT:** whichever side carries the higher `alignment_score` in the fusion panel,
when `_select_regime` can confirm it and no WAIT-class rule fires. On all 125 rows the directive bias, the panel
`dominant_side` and the emitted side agree (70 LONG, 55 SHORT), so the emitted side is the panel's, unmodified.

The three prior claims. "R1-R8 are predicates over an `_fstate` fed by LLM specialist output" is **refuted for
this window**: the predicates hold, the findings are mechanical. "The confidence score restates the directive and
reads nothing else" is **partly refuted**: E3 restates it, but E1 reads the panel counts, P1 the veto, P2 the
geometry's R:R, TRANSITION_ALIGN the onset - though E1 and E3 both descend from the panel that made the directive
and P3/P4 enter only `counterfactual_net`, so the score is mostly the panel counted twice. "`_recipe_stops` reads
every candidate in the construction menu" is **confirmed**, and it matters: the stop is the tightest recipe stop
any candidate on that side offered, not the stop of the setup the signal names.

Structural blindness found while tracing: `volume_profile` is degraded on 892 of 892 panels
(`developing_va_unimplemented` 867, `developing_va_disabled` 25), so `_fstate(vp)` is permanently `None` and R8's
`_fstate(vp) != "CONTINUATION"` escape can never close. `large_trades` gave a directional bias 3 times in 892;
svi was degraded on 334 (`stale_clock` 314), options on 347.

## 2. One row per constructed signal

`signal-features.json`, 125 rows, one per constructed signal: the directive (regime, bias, conviction,
`primary_p`, dimensions aligned, rules fired, invalidation, age at use), the fusion panel, six specialists (state,
bias, degraded, provider), the emission decision (net, final tier, primary reason, every component and gate row),
the geometry (entry, stop, targets, stop source, risk ticks, ATR, cap exceeded), trigger, product, session, era
and the scorer's verdicts. All 125 resolved a panel, an `EMITTED` attempt row and a directive.

## 3. Does any decision-time input separate winners from losers?

Nothing survives multiple comparisons. `discrimination.md` reports 305 cells with n >= 5 across the three era
blocks, two tests each, about 610 tests. It flags 23 cells at |z| > 2; chance alone predicts about 28 at that
threshold. The largest |z| anywhere is +3.43, against a Bonferroni threshold of 3.66. The features that look like
discriminators are four restatements of one axis, the panel's aligned-dimension count, all monotone the same way.
`n_agree` 1/2/3 gives T1 0.274 (n=62), 0.514 (n=37), 0.591 (n=22). `d_conviction` WEAK/MODERATE/STRONG gives
0.317 (n=82), 0.556 (n=36), 0.714 (n=7). `net_bucket` <2.5 and 4-6.5 give 0.343 (n=70) and 0.548 (n=31); tier
LOW/MEDIUM gives 0.359 (n=92) and 0.545 (n=33). Every z there is inside |1.8| except `n_agree = 1` at -2.14. The
sharpest single contrast is the pipeline's own emission floor, computed and persisted on every signal but
enforced only on GC: 74 of the 125 emitted signals carry a blocking `primary_reason` that never fired
(`SCORE_BELOW_FLOOR` 64, `H4_RISK_UNDER_MIN_T1` 10).

| own-floor verdict | n | T1 | SE | T2 | SE | T3 | SE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| would pass | 51 | 0.529 | 0.070 | 0.353 | 0.067 | 0.275 | 0.062 |
| would block | 74 | 0.324 | 0.054 | 0.243 | 0.050 | 0.189 | 0.046 |

Two-proportion z: T1 +2.29, T2 +1.33, T3 +1.12. It is almost the same variable as product and cannot be read as
independent. The cross-tab is GC 42 pass / 0 block, ES 4/20, NQ 5/54, because GC runs `emission_decision: enforce`
while ES and NQ run `shadow`. Restricted to ES and NQ the contrast is 6/9 = 0.667 against 24/74 = 0.324, z =
+2.02, on a pass arm of nine rows. `n_agree` is confounded the same way: GC holds 20 of the 22 rows at
`n_agree = 3`, NQ holds 42 of the 62 at `n_agree = 1`. Three flagged cells do not reduce to that axis and none
replicates: `d_invalidation = DELTA_FLIP` (n=14, T1 0.071, z -2.56), `r5_fired = True` (n=15, 0.133, z -2.16),
`liq_agrees = opposes` (n=7, 0.857, z +2.42).

## 4. Is each component directionally right on its own?

Every directional opinion since 2026-09-01, deduplicated to one per (component, product, 30-minute bucket)
keeping the first, scored against the sign of the close-to-close move in `public.minute_bars` at +60 and +240
minutes, with a bar required within 5 minutes of the target and flat moves excluded. 1,503 of 1,558 raw votes
scored. Chance is 0.500.

| component | n60 | acc60 | SE | z | n240 | acc240 | SE | z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| specialist:liquidity | 239 | 0.502 | 0.032 | +0.06 | 229 | 0.480 | 0.033 | -0.59 |
| specialist:options | 210 | 0.462 | 0.034 | -1.10 | 203 | 0.468 | 0.035 | -0.91 |
| specialist:svi | 150 | 0.440 | 0.041 | -1.47 | 147 | 0.449 | 0.041 | -1.24 |
| specialist:cumulative_delta | 79 | 0.519 | 0.056 | +0.34 | 73 | 0.493 | 0.059 | -0.12 |
| specialist:large_trades | 3 | n<5 | . | . | 2 | n<5 | . | . |
| specialist:volume_profile | 0 | n<5 | . | . | 0 | n<5 | . | . |
| fusion:dominant_side | 367 | 0.466 | 0.026 | -1.30 | 350 | 0.469 | 0.027 | -1.18 |
| fusion:flow_vote COHERENT | 162 | 0.438 | 0.039 | -1.57 | 158 | 0.462 | 0.040 | -0.95 |
| directive:bias | 73 | 0.438 | 0.058 | -1.05 | 73 | 0.425 | 0.058 | -1.29 |
| directive:bias @WEAK | 47 | 0.362 | 0.070 | -1.90 | 46 | 0.391 | 0.072 | -1.47 |
| emitted:signal_side | 136 | 0.441 | 0.043 | -1.37 | 132 | 0.409 | 0.043 | -2.09 |

No component is distinguishable from a coin at either horizon. Every one sits at or below 0.500 except liquidity
at +0.002 and cumulative_delta at +0.019, both inside their own error. The aggregates - fusion dominant side,
directive bias, emitted side - sit furthest below chance, so aggregation recovers no edge from the parts. Only
two per-product cells pass |z| = 2, both NQ: `directive:bias` 27 votes at 0.296 (z -2.12) and
`emitted:signal_side` at 240 minutes, 49 votes at 0.286 (z -3.00). Neither replicates: across the era split that
second one runs 0.350 pre (n=100, z -3.00) and 0.594 post (n=32, z +1.06), its NQ arm 0.256 pre (n=43) against
0.500 post (n=6). That is noise changing sign, not a regime.

## 5. Why ES and NQ went silent

```sql
select instrument, (created_at at time zone 'UTC')::date as d, outcome,
       coalesce(failed_gate,'-') as failed_gate, count(*)
from booksmart_data.signal_attempts
where created_at >= '2026-09-14' and created_at < '2026-09-19' group by 1,2,3,4;
```

| product | day | EMITTED | GATED | MECH_WAIT | BIAS_INVALID | POS_OPEN | SKIPPED |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ES | 09-14 | 5 | 0 | 111 | 3 | 13 | 1 |
| ES | 15 / 16 / 17 | 0 / 0 / 0 | 0 / 0 / 0 | 112 / 130 / 132 | 0 / 6 / 4 | 0 | 1 each |
| ES | 09-18 | 0 | 0 | 72 | 0 | 0 | 52 |
| NQ | 09-14 | 17 | 0 | 96 | 1 | 18 | 1 |
| NQ | 15 / 16 / 17 | 0 / 0 / 0 | 0 / 0 / 0 | 109 / 132 / 132 | 3 / 4 / 4 | 0 | 1 each |
| NQ | 09-18 | 0 | 0 | 69 | 3 | 0 | 52 |
| GC | 15 / 16 / 17 / 18 | 4 / 7 / 4 / 3 | 4 / 2 / 6 / 6 | 92 / 96 / 107 / 90 | 4 / 4 / 0 / 5 | 9 / 28 / 20 / 9 | 1 / 1 / 1 / 13 |

Nothing gated, vetoed or failed construction. ES and NQ recorded zero `GATED` rows Tue to Thu; every attempt
stopped at `MECH_WAIT`, meaning the directive was NEUTRAL and the cycle never reached the emission scorer, the
geometry or a gate, while GC ran the same cycles and emitted 4 to 7 a day. `staging_mech_directives` shows why:
ES produced 0 directional directives of 21, 24 and 24 on 09-15, 09-16 and 09-17, NQ 0 of 21, 24 and 24,
`dimensions_aligned` averaging 0.00 on every one, against GC's 3 to 6 a day at 0.26 to 0.50. The conflict rules
are not the cause - R6 fired 6 to 9 times a day and R8 once or twice against those 21 to 24 directives, so most
cycles went NEUTRAL with no rule firing at all.

The proximate cause differs by product. On ES the panel still named a dominant side on 13 of 21 panels (09-15)
and 13 of 24 (09-16) and the directive refused anyway, because `_select_regime`'s continuation branch needs a
non-degraded svi and svi was degraded on 12 of 21, 20 of 24 and 22 of 24 panels those days, `volume_profile` on
all. On NQ the panel itself lost dominance: 5 of 21, 2 of 24, 1 of 24, then 0 of 22. Feed staleness is Friday
only and is the U6 expiry, not the cause of the Tue-to-Thu silence: the 09-18 `SKIPPED` rows are `FEED_STALE`
with ages to 21,053 s (ES) and 21,038 s (NQ) against a 120 s threshold, 56 each, GC taking 12 topping at 4,180 s.

## What I could not measure

- Whether an edge exists in the T1-against-stop race rather than in the sign of a fixed-horizon return. Item 4
  tests the sign; a strategy can be at chance there and profitable through geometry. The two agree here (0.441 on
  the 60-minute sign, n=136; 0.408 on T1-first, n=125), but agreement is not proof.
- Post-era anything: 30 constructed signals sit after the boundary, 26 of them GC, so every post-era cell that
  matters is at or near n<5. `volume_profile` and `large_trades` as components: 0 and 3 scorable votes. Whether
  enforcing the floor on ES and NQ would help: confounded with product, unconfounded arm n=9.
- No command failed. Bash was not used; every query ran through PowerShell.

## What the numbers rule in and out

- **Ruled out: an LLM is corrupting the direction.** No LLM output entered the decision path. All 5,352
  specialist findings in the window are mechanical.
- **Ruled out: one component is inverted or is dragging the rest down.** Every component is at chance on its own
  and none is significantly wrong, so removing any one would leave the others at chance.
- **Ruled out: the wrongness enters at the gates, the geometry or the trigger.** No feature of the score, tier,
  risk distance, ATR ratio, stop source, trigger or session separates winners from losers over 610 tests.
- **Ruled in: the wrongness enters at the source, in what the dimensions measure.** The pipeline's side is the
  fusion panel's side on all 125 signals, unmodified, and the panel's side is right 46.6% of the time over 367
  independent votes. The downstream layers are faithful, which is why the emitted side lands there too (0.441).
- **Ruled in, weakly: more agreement is better, but that is the same statement as "GC is better".** The
  aligned-dimension count, conviction, net score and tier all order outcomes monotonically, and all four are
  confounded with product, which is itself only z = +1.80.
- **Ruled in: ES and NQ did not go quiet because a filter tightened.** They went quiet because the dimensions
  stopped aligning, and on ES because a degraded svi blocks the only branch that can confirm a continuation. With
  `volume_profile` degraded on 892 of 892 panels and svi on 334, the panel votes on two or three live dimensions
  of six, the same scarcity that puts `n_agree = 1` on half the population.
