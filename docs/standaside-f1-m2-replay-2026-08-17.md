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

`dimensions_aligned >= 2`, which is the emit threshold for the class F1 creates:

| rule | panels at >= 2 | of 639 |
| --- | --- | --- |
| old | 36 | 5.6% |
| F1 | 63 | 9.9% |
| F1 + B1 | **60** | **9.4%** |

So the shipped change is **+24 panels at the emit threshold**, and B1 costs F1 three
of them.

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

**18 is an upper bound, and the reason is worth keeping.** Making a panel COHERENT
can newly *fire* a WAIT-class rule as well as newly satisfy a regime: R1
(flow-vs-absorption), R5 (options fade) and R7 all read `flow_direction` together with
`flow_agreement == "COHERENT"`, so a panel that fired nothing before can fire one of
them after. Those need context the staging tables do not carry (absorption events,
`vol_30m`, the walls, `svi_pressure_price_divergence`), so they could not be replayed.
The bound stands; the exact count needs a live shadow window.

---

## 4. What the 18 look like, and it is the clean case

Every one of the 18 is `svi DRIFT_* + cumulative_delta BALANCED`, nine LONG and nine
SHORT, with no state-leg `r3_raw` on any of them. Not one is a counter-state panel.

That is exactly the shape F1 was built for: a directional SVI standing beside a delta
leg that is genuinely balanced rather than opposed. F1's entire measured live benefit
comes from the abstention rule, and B1 takes none of it away.

---

## 5. Correction: "half of F1's class is inert" was read off the pooled data

The seam test's structural finding stands: `_select_regime` requires the SVI state
itself to be `TRENDING_*` / `DRIFT_*` before any `CONTINUATION_*`
(`mech_directive.py:822-835`), so a COHERENT vote carried by the delta leg alone can
never reach a directional regime. What was wrong is the size I attached to it.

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

**Redundant at the CONTINUATION seam.** `_select_regime` already requires `not
r3_raw` for both continuation arms (`mech_directive.py:822-835`), and `r3_raw` is true
on exactly the counter-state set: svi ABSORBING or delta DIVERGENT (`:531-535`). A
counter-state panel could not have reached a continuation regime with or without B1.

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
| LLM | 150 | 65 |
| mech | **0** | 0 |

The other 85 in the LLM era are already WARMING-blocked by a degraded SVI.

So **on the live mechanical path today, B1 is insurance rather than a corrective.**
The reason is the state distribution: the mechanical SVI classifier emitted ABSORBING
on 4 of 1,474 rows. B1 becomes load-bearing the moment `AI_SPECIALIST_ENABLED` returns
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
