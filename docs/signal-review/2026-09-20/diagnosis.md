# Signal diagnosis, 2026-09-20: where the wrongness enters

Population: the 125 constructed signals and 67 `EP` emissions with `generated_at >= 2026-09-01T00:00Z`,
scored on `public.minute_bars`. Two measurement legs ran on Opus; their reports are
`edge-decomposition.md` (Leg A) and `feature-attribution.md` (Leg B) beside this file. Every number
below is from one of them, and the ones this verdict turns on were re-checked by the orchestrating
session (container env, `staging_specialist_findings` provider counts, signal 482's geometry).

## Verdict

**The fault is in the data analysis, at the first step: the dimension classifiers give a direction
that does not predict direction.** Each component's vote is a coin flip at 60 and 240 minutes, the
fusion panel adds them into a side that is right 46.6% of the time (n=367), and that side is copied
to the signal unmodified on 125 of 125 rows. Nothing after the panel (score, tier, floor, trigger,
geometry) separates winners from losers, so nothing after it can repair it. The pipeline plumbing is
mostly sound, and the emission process adds three defects on top of a side that carried no
information to begin with.

## Layer by layer

| Layer | Test | Result | Verdict |
|---|---|---|---|
| Inputs reach the decision | provider of every finding since 09-01 | 5,388 of 5,388 `mech`; `AI_SPECIALIST_ENABLED=false` on all three containers | No LLM in the path. The side is 100% mechanical |
| Panel completeness | degraded flags over 892 panels | `volume_profile` degraded 892 of 892 (`developing_va_unimplemented`); svi 334 (`stale_clock` 314); options 347; `large_trades` voted 3 times | **Defect.** The panel votes with three of six dimensions |
| Component direction | each bias against the forward sign, deduplicated per 30 minutes | liquidity 50.2% (n=239), cumulative_delta 51.9% (n=79), options 46.2% (n=210), svi 44.0% (n=150) | **Root cause.** No component beats a coin |
| Fusion | dominant side against the forward sign | 46.6% at 60 minutes (n=367) | Adding coins gives a coin |
| Directive, score, tier | 305 feature cells against T1-first and T2-first | 23 flags past 2 SE against about 28 expected by chance; largest z 3.43 against a Bonferroni bar of 3.66 | Nothing the pipeline knew discriminates |
| Emitted side | sign accuracy; side kept and ladder replaced by k x sigma60 | 42% at 60 minutes (n=122), 38% at 240; k=1 T1-first 36% against 50% (z -3.1, n=118) | The side is below a coin with the printed geometry removed |
| Trend alignment | T1-first by tercile of the prior 60-minute move | against 29% (n=41), mid 39% (n=41), with 53% (n=43); NQ fires against the move on 64% of signals | **Defect.** The one variable with a measured spread is not a pipeline input |
| Stop placement | stop over sigma60; mirror control after a stop | median stop 0.49 sigma60; after a stop the adverse mirror is reached 70% against T1 54% within 240 minutes (n=74) | The stop is inside the noise, but "right call, tight stop" is ruled out |
| Construction validity | emission-minute close against the printed span | 20 of 125 born decided: 10 already past their stop (10 losses), 10 already past T1 (10 wins) | **Defect.** Manufactures losses and flatters the win column |
| Entry staleness, re-emission | fresh against stale half; first against later in run | 39% against 43%; 38% against 43% | Ruled out as drivers |
| ES and NQ silence, Tue to Thu | attempts by outcome | every attempt `MECH_WAIT`; continuation needs a non-degraded svi, and svi was degraded 12 of 21, 20 of 24, 22 of 24 | **Defect.** `stale_clock` on svi silences two products |

## What this means for 80%

With no directional edge, the win rate is set by geometry alone: a target at distance t with a stop
at distance s is reached first with probability s / (s + t). That is 50% for T1 at 1R, 33% for T2 at
2R and 25% for T3 at 3R, which is what the tape shows (51, 36 and 28 of 125 against an expected 56.5,
38.4 and 29.1). An 80% rate can be printed today by placing the stop four times further than the
target, and it would have zero expectancy before costs, so it is not a better signal.

At a 1R to 1R race the win rate equals the directional accuracy at that scale. The best cohort
measured anywhere in this data is 53% (signals with the prior move). No component exceeds 51.9%.
So 80% is not a tuning distance from here. It needs a direction input with a large measured edge,
and nothing in the present panel has any.

## Defects, in the order they should be worked

1. **No input is screened for edge before it votes.** Ledger 8.61 and 8.62 found the same for the
   episode types on 09-12. The repair is a standing screen: each dimension state is scored against
   the forward tape on history, a state votes only while it shows an edge, and its sign is the
   measured one (8.62 filed the accepted break for the other side for exactly this reason).
2. **The panel fades the last hour and the tape punishes it.** Alignment with the prior 60-minute
   move is worth 24 points of T1-first rate across terciles and is not an input.
3. **Half the panel is blind.** `volume_profile` has never voted, and svi's `stale_clock` both
   weakens the panel and silenced ES and NQ for three days.
4. **Construction prints geometry the market has passed.** 20 of 125. Re-anchoring keeps the
   emission; rejecting would lower the count.
5. **The stop is the tightest any candidate offered, not the named setup's**, at a median 0.49 of
   one hour's noise. It does not create or destroy edge, but it makes each outcome noise.

## Caveats

- One month of tape in one regime. Signals arrive in same-side runs on a few days, so the effective
  n is below the printed n everywhere.
- The 30 signals after the 09-14T16:35Z deploy sit at the null rather than below it on every measure
  (k=1 50%, 240-minute accuracy 70%, n=27 to 30, 26 of them GC). Too few to call a change.
- The trend-alignment spread is in-sample. It needs a forward test before it is trusted.
