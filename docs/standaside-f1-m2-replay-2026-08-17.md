# M2: what F1 + B1 actually change, replayed over stored panels

Closes M2, the last major of the F1 gate that was mine. The Opus leg asked for the
replay of the stored panels through `synthesize_directive`, reporting the non-WAIT
directive delta and how many panels carry `dimensions_aligned >= 2`.

Answered against stored history, not against reasoning. Every number below comes
from re-fusing real findings through the real `fuse_panel`, joined to the directive
that was actually produced for the same panel.

---

## 1. The dataset, and the split that changes the answer

`booksmart_data.staging_specialist_findings`: 8,967 rows over 1,475 panels. It pools
**two different worlds**, separated by the `provider` column, and the pooled reading
is misleading in both directions.

| era | `provider` | panels | window | what it is |
| --- | --- | --- | --- | --- |
| LLM | `deepseek`, `openrouter` | 836 | 2026-06-29 to 2026-08-04 | the LLM specialists |
| mech | `mech` | 639 | 2026-08-05 to 2026-08-17 | the mechanical classifiers |

Live configuration, measured from inside `booksmart-booksmart-1`, is
`specialist_enabled=False` and `mech_dimensions_enabled=True`. **Only the 639 mech
panels describe the path F1 ships into.** They are evenly spread: GC 213, ES 212,
NQ 213, over 13 days.

Joined to `booksmart_data.staging_mech_directives` for the directive each panel
actually produced. 1,324 stored directives, all 1,324 joinable on `panel_id`.

The baseline that sets the scale: of the 638 stored `mech` directives, **593 are
BALANCE, 44 COILING, and 1 is CONTINUATION_DOWN**. The live path currently emits one
directional directive in 638 panels.

---

## 2. Mech era: flow agreement, and the emit threshold

Three rules replayed over the same panels. `old` is the pre-F1 rule transcribed from
`git show 694dda7^`; `F1` is 694dda7 as committed; `B1` is HEAD.

| flow agreement | old | F1 | F1 + B1 |
| --- | --- | --- | --- |
| COHERENT | 4 | 81 | **78** |
| INCONCLUSIVE | 309 | 232 | 235 |
| INTERNAL_DISAGREE | 3 | 3 | 3 |
| WARMING | 323 | 323 | 323 |

`dimensions_aligned >= 2`, which is the emit threshold for the class F1 creates
*when no aligned regime onset is in force*:

| rule | panels at >= 2 | of 639 |
| --- | --- | --- |
| old | 36 | 5.6% |
| F1 | 63 | 9.9% |
| F1 + B1 | **60** | **9.4%** |

So the shipped change is **+24 panels at the emit threshold**, and B1 costs F1 three
of them.

**Gate 2, A2-4: that qualifier is not decoration.** `TRANSITION_ALIGN` adds +1.0 when
the aligned regime onset matches the signal direction (`emission.py:511-521`, fed live
at `orchestrator.py:2331`), so a `dimensions_aligned = 1` panel emits at 3.25 with an
onset where it scores 2.25 without one. Every count in this section and in the funnel
below is therefore a floor, understated by whatever share of the `dims == 1` panels
coincide with an aligned onset. The onset history is not in the staging tables, so it
is not sized here.

---

## 3. The non-WAIT delta: a funnel, not a single number

A newly-COHERENT flow vote does not become a directive on its own. Four gates stand
between them, and each was applied against real stored output rather than assumed.

| step | mech | LLM |
| --- | --- | --- |
| 1. newly COHERENT (old said no, B1 says yes) | 74 | 64 |
| 2. and no WAIT-class rule fired on that panel | 46 | 23 |
| 3. and the SVI state admits CONTINUATION | 44 | 1 |
| 4. and `dimensions_aligned >= 2` | **18** | - |

**18 panels of 639 (2.8%)** would flip from a WAIT-class BALANCE to a directional
CONTINUATION at or above the emit threshold. They actually produced BALANCE on 12 and
COILING on 6, every one of them with `dimensions_aligned = 0`.

**Gate 2, A2-1: this funnel measures the CONTINUATION route only, and that is a
scope, not a narrowing.** `_select_regime` checks reversal FIRST
(`mech_directive.py:814-818`) and those two arms carry no SVI-state gate, so step 3
removes an entire second route rather than filtering a population. It removes the one
the gate-1 blocker lived on. Measured on the same window: of the 74 newly-COHERENT
mech panels, **2** carry any `rev_count` source at all and both are `large_trades
ABSORBED`; **none** of the 7 whose SVI state cannot reach continuation carries one. So
the omitted route is worth at most 2 panels of 639 here, before the `pt_opposes` test
the staging tables cannot supply cuts it further. That is a small number today and it
is the number this document should have printed rather than assumed.

**Gate 2, A2-2: step 2 filters on the PRE-F1 stored `rules_fired`.** F1 changes which
rules fire in both directions, so the 46 is the count of panels that fired no
WAIT-class rule *before* the change, not after it. The next paragraph handles the
direction that shrinks the answer; the direction that grows it - a panel that fired a
WAIT-class rule pre-F1 and stops firing it once the flow vote exists - is not
represented at all.

Against a live baseline of one directional directive in 638, that is the difference
between a system that never speaks and one that speaks roughly twice a day.

The 28 panels lost at step 2 are pre-empted by a WAIT-class rule that runs before
`_select_regime` at all: R6 chop / rotation inside value on 26, R8 on 1, R3 on 1.

**By instrument: GC 16, ES 2, NQ 0.** Newly-COHERENT splits GC 47 / NQ 16 / ES 11, so
NQ is not short of flow votes; it is short of the other dimensions. Measured cause:
NQ's `options` finding is non-degraded on **27.7%** of mech panels against ES 68.4%
and GC 71.4%. With one of the three non-flow dimensions dark three quarters of the
time, NQ rarely reaches `dimensions_aligned >= 2` whatever the flow vote says. That
is `rth_only=True` on NQ's CBOE feed (AGENTS.md, T20) surfacing in the fusion
arithmetic, and it is a separate problem from this one.

**18 is an upper bound, and the reason is worth keeping.** Making a panel COHERENT can
newly *fire* a WAIT-class rule as well as newly satisfy a regime, so a panel that fired
nothing before can fire one after. Those rules need context the staging tables do not
carry (absorption events, `vol_30m`, the walls, `svi_pressure_price_divergence`), so
they could not be replayed. The bound stands; the exact count needs a live shadow
window.

**Gate 2, A2-3: the rules named here were wrong, two of the three.** Only **R1**
(flow-vs-absorption, `mech_directive.py:469-477`) reads `flow_direction` together with
`flow_agreement == "COHERENT"`. **R5** (options fade, `:595-598`) reads
`flow_direction` alone with no COHERENT gate, so F1 reaches it by a different route.
**R7** (`:614-621`) reads neither - it is sweep age, `large_trades` state and
`liquidity` BREAKOUT - and it is not WAIT-class either, so it does not belong in this
paragraph at all.

---

## 4. What the 18 look like, and it is the clean case

Every one of the 18 is `svi DRIFT_* + cumulative_delta BALANCED`, nine LONG and nine
SHORT, with no state-leg `r3_raw` on any of them. Not one is a counter-state panel.

That is exactly the shape F1 was built for: a directional SVI standing beside a delta
leg that is genuinely balanced rather than opposed. F1's entire measured live benefit
comes from the abstention rule, and B1 takes none of it away.

---

## 5. Correction: "half of F1's class is inert" was read off the pooled data

The seam test's structural finding stands with one word corrected, and the word is
load-bearing: `_select_regime` requires the SVI state itself to be `TRENDING_*` /
`DRIFT_*` before any `CONTINUATION_*` (`mech_directive.py:825`, `:832`), so a COHERENT
vote carried by the delta leg alone can never reach a **continuation** regime. It was
written here as "a directional regime", which is false: the reversal arms at `:814-818`
carry no SVI-state gate, and gate 2 (A1-4, A2-1) produced a delta-carried panel that
reached `REVERSAL_TOP` with an empty `rules_fired`. That route is now closed by the
lone-leg guard on `reversal_candidate`, but the sentence was wrong when written and the
funnel above rests on it. What was also wrong is the size I attached to it.

The carrier distribution **inverts between the two eras**:

| newly-COHERENT panels carried by | LLM | mech |
| --- | --- | --- |
| `cumulative_delta` alone (cannot reach CONTINUATION) | 64 of 64 | 7 of 74 |
| `svi` alone (can) | 0 | 67 of 74 |

On the LLM path F1 would have been almost entirely inert at the directive layer. On
the mechanical path it is not, because the mechanical SVI classifier publishes a
directional state far more often than the LLM specialist did. The pooled figure is
what produced "half", and the pooled figure describes no system that runs.

---

## 6. Where B1 bites, and where it is redundant

Worth recording precisely, because two of the three routes are not obvious.

**Redundant at the CONTINUATION seam, but NOT for the reason given here.** This
paragraph said `_select_regime` already requires `not r3_raw` for both continuation
arms and that `r3_raw` is true "on exactly the counter-state set". Both halves are
wrong, and gate 2 turned on the second one.

`r3_raw` has a THIRD source, `inputs.svi_pressure_price_divergence` (`:564-568`),
which is a ctx input and not a leg state at all, so it can be true with no
counter-state leg present. `_COUNTER_STATES` is a set of leg states and cannot see it
by construction. That is the gate-2 blocker A1-5, and it is why B1's sufficiency
argument, which rested on this sentence, did not hold.

The `not r3_raw` guard on the continuation arms is also unreachable rather than
redundant: reaching `_select_regime` with `r3_raw` true requires `wait_class` false,
which requires `reversal_candidate` true, and a true `reversal_candidate` always
returns from the reversal block above it. So no panel is ever refused a continuation
by that clause. What actually keeps a counter-state panel out of a continuation regime
is the SVI-state gate beside it, plus B1 collapsing the vote in the first place.

**Load-bearing at `dominant_side`.** That is the route the blocker described. A
COHERENT flow vote sets `dominant_side`, which feeds `reversal_candidate`
(`:456-458`), and the `REVERSAL_*` arms carry **no r3 guard** while the counter-state
is itself what supplies `rev_count >= 1` (`:437-440`). Without B1 a lone DIVERGENT or
ABSORBING leg supplies both the direction and the reversal evidence, out of one leg
that is reading against itself. B1 removes the direction and the candidate collapses.

**Load-bearing at the score.** `dimensions_aligned` has no r3 guard either, and
neither does R4's `_dims_for_side(dominant) < 2`.

**How often the bootstrap shape occurs, and this is the honest qualification:**

| era | panels where the lone directional leg IS the counter-state leg | of those, panels B1 actually changes |
| --- | --- | --- |
| LLM | 150 | 59 |
| mech | **0** | 0 |

The other 91 in the LLM era are already WARMING-blocked by a degraded SVI.

**Gate 2, M2-DOC-1: that row read 65 and 85 when written.** Re-measured against the
same dump, it is 59 changed and 91 WARMING-blocked. The 150 is unchanged and no
conclusion moves.

So **on the live mechanical path today, B1 is insurance rather than a corrective.**
The reason is the state distribution: the mechanical SVI classifier emitted ABSORBING
on **1 of 639** mech rows. This document first said "4 of 1,474", which pools the two
eras it exists to separate; the other three are `deepseek` rows. The corrected figure
STRENGTHENS the point rather than weakening it, which is why it is worth stating
plainly: on today's path the bootstrap shape is rarer still.

B1 becomes load-bearing the moment `AI_SPECIALIST_ENABLED` returns
to true, which is the configuration the blocker was measured against and a
configuration this system has run in for most of its life. That is the argument for
shipping it now rather than filing it.

Related: **no COHERENT panel in either era carries `EXHAUSTION(svi_absorbing)`.** That
zero proves little on its own, since the denominator is 4 ABSORBING rows in 1,474.

---

## 7. Reproduction

Dumps and scripts are in the session scratchpad, not tracked. The two queries that
produce them:

```sql
SELECT panel_id, instrument, coalesce(provider,'?'), specialist_key,
       coalesce(bias,''), coalesce(state,''), degraded, generated_at
  FROM booksmart_data.staging_specialist_findings ORDER BY panel_id;

SELECT panel_id, instrument, brief_mode, coalesce(regime,''), coalesce(bias,''),
       coalesce(conviction,''), coalesce(dimensions_aligned,-1), coalesce(rules_fired,'')
  FROM booksmart_data.staging_mech_directives ORDER BY panel_id;
```

Run through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql
-U booksmart -d booksmart -t -A -F "|"`, then re-fused with the real `fuse_panel`
against the pre-F1 rule taken from `git show 694dda7^:src/booksmart/ai/specialists/fusion.py`.
