# Why mech has never decided a signal

Diagnosis 2026-08-11. **Nothing was fixed** (project rule: no autonomous bug fixes, and a fix here
makes the system MORE active on the live emission path). This records the probes and their numbers so
the next session re-measures instead of re-arguing.

Supersedes one conclusion of `tasks/specialist-darkness-diagnosis-2026-08-06.md`. That document was
correct on its evidence and is still correct on most of it; the single claim that has since been
overturned is named in **What changed since 08-06** below.

## Verdict

**The reward-delta floors are calibrated to the p95 of the delta distribution, so by construction 95%
of timeframe windows produce no verdict.** The mechanical `cumulative_delta` classifier maps "no
verdict" to `BALANCED` with bias `NEUTRAL`. A NEUTRAL delta leg collapses the fusion flow vote, and a
coherent flow vote is the only door to a directional regime. So the directive is `NEUTRAL` / `WAIT`
on every cycle, and no signal is ever built from the mechanical path.

The LLM specialist did not have this problem because it received the same reward-check line as ONE
input among many and made its own STATE call from the raw per-timeframe deltas. The mechanical
classifier is strictly bound to the verdict line, so it inherits the p95 gate as an absolute.

This is a design defect in the collapse rule, not a crash, not a misconfiguration, and not a
regression in the floors. The floors are doing exactly what they were calibrated to do.

## The chain, each link measured

1. `docs/calibration-guide.md:114` defines the floor: "**Locks the reward delta floors := p95.**" So
   P(a given window clears its floor) is 0.05 by definition.
2. `prompt_builder._format_reward_check` emits a per-TF verdict only when the delta clears that floor.
3. `mech_dimensions.classify_cumulative_delta:407-409` maps "no verdict at all, and some timeframe was
   a complete read below the delta floor" to `BALANCED` / `NEUTRAL`.
4. `fusion.fuse_flow_vote:238-257` requires every present healthy flow leg to carry the SAME non-zero
   bias for `COHERENT`. A present-NEUTRAL leg collapses it to `INCONCLUSIVE`.
5. `mech_directive._select_regime:797` reaches a directional regime only via `CONTINUATION_UP/DOWN`
   (needs `COHERENT`) or the reversal gate. Otherwise `COILING` / `BALANCE`.
6. `BALANCE` maps to `bias=NEUTRAL` (`:663-668`), which forces `n=0` (`:671`) and `conviction=WAIT`
   (`:672`).

`classify_cumulative_delta`'s own docstring (`:387-390`) predicts link 4 in as many words: "a
present-NEUTRAL delta leg collapses the flow vote to INCONCLUSIVE". The consequence was written down;
the duty cycle it would run at was not.

## Measured

All queries against the production DB, approved by the operator. Note the shape, which the previously
recorded command got wrong in three places: the database is `booksmart`, `booksmart_data` is a
**schema**, signal fields live in a `payload` jsonb, and the time column is `generated_at`.

**Signals, all time.** 271 rows, providers `deepseek` and `openrouter` only. **Zero `mech`.** Newest
signal of any kind **2026-08-04**. No row has the provider field absent.

**Directives.** 1023 rows, 2026-07-19 to 2026-08-11. In `brief_mode=mech`, last 7 days: **337 rows,
337 NEUTRAL, 337 WAIT, `dimensions_aligned=0` on all 337.**

`dimensions_aligned=0` is NOT an independent finding: `:671` counts dims for the directive's own bias,
which is NEUTRAL, so 0 is definitional. The 08-06 document already ruled this out and was right.

**Rules fired.** 251 of 337 (74.5%) fired NO rule at all. This refutes, for this window, the recorded
belief that the WAIT rate is R3/R6 vetoing: three quarters of it is falling through to the BALANCE
default. Where a rule does fire it is R6 (61 of 86).

**Flow vote (the door), before vs during mech:**

| window | panels | `agreement=COHERENT` |
|---|---|---|
| LLM specialists, 07-19 to 08-05 | 728 | 26 (17 SHORT, 9 LONG) = 3.6% |
| mech dimensions, since 08-05 | 349 | **0** |

At the prior base rate, P(0 in 349) is about 3e-6.

**`cumulative_delta` bias, healthy (non-degraded) findings only:**

| era | directional | NEUTRAL |
|---|---|---|
| LLM | 336 / 623 = **53.9%** | 287 |
| mech | 6 / 230 = **2.6%** | 224 |

`svi` over the same split is 19.1% then 21.1% directional, so SVI is fine and slightly better. The
collapse is one leg.

**`cumulative_delta` STATE:**

| era | BALANCED | TRENDING | DIVERGENT | UNREWARDED |
|---|---|---|---|---|
| LLM | 110 (17.7%) | **195** | 303 | 15 |
| mech | **218 (94.8%)** | **0** | 6 | 6 |

94.8% BALANCED against a p95 floor that predicts 95%. `TRENDING` has never occurred.

**Control, per instrument, mech era.** This is the dose-response test:

| instrument | 5m delta floor | BALANCED |
|---|---|---|
| ES | 1750 `[p95 rule; M]` | 78 / 78 = 100% |
| NQ | 600 `[p95 rule; M]` | 71 / 71 = 100% |
| GC | 200 | 69 / 81 = 85.2% |

The product with the lowest floor is the only one that ever escapes BALANCED. GC's floors match its
own measured p95 (`docs/es-calibration-plan.md:48`, the GC baseline table: 5m 221 / 10m 344 / 15m 431
/ 30m 619 / 1h 866 / 4h 1554 / 8h 1839 against configured 200 / 400 / 500 / 600 / 800 / 1600 / 1600),
so all three are p95 by design and none is misconfigured relative to its own calibration.

ES and NQ at exactly 0 of 78 and 0 of 71 is a weaker observation than it looks: at a 5% escape rate
P(0 in 78) is 0.018, so they may be additionally over-floored relative to their own tape, but that is
NOT established here and should not be reported as if it were.

## Ruled out

- **A classifier is crashing.** `621416b` (2026-08-05) added `classifier_error` as a distinct failure
  class precisely so a crash could not hide as `no_own_input`. **Zero `classifier_error` rows** across
  all six dimensions in both eras.
- **The pipeline is stalled.** 2094 mech finding rows since the flip, all three products.
- **The floors regressed.** They match the calibration doc and the measured GC p95.
- **`dimensions_aligned=0` is a separate defect.** It is definitional downstream of NEUTRAL.
- **SVI starved the door.** SVI is marginally MORE directional under mech (21.1% vs 19.1%).

## What changed since 08-06

That document concluded mech was not a distinguishable regression, on P(0 non-WAIT in 82) = 0.054 at
n=82. That was sound at the time. At **n=337** the same test gives about 6e-6, and the flow-vote probe
localises it to one leg. The 08-06 verdict "they have never been directional" holds for the LLM era's
low rate; what is new is that the mechanical era's rate is not low, it is **zero**, and the mechanism
is now identified.

Its finding that `volume_profile` always DEFERs by construction is unchanged and is a SECOND dead
dimension, independent of this one.

## Candidate fixes, for the operator to rule on. None applied.

Each changes what the live system emits, so each needs the more-active flag before it ships.

1. **Separate the floors.** A p95 floor is right for "this delta is exceptional" and wrong for "this
   delta has a sign". Give the reward check a second, much lower significance floor (say p60 to p70)
   for the directional read, keeping p95 for the REWARDED/exceptional verdict. Largest change, and the
   most likely to be correct: it fixes the category error rather than tuning around it.
2. **Stop treating "no verdict" as balance.** Make `classify_cumulative_delta` return the majority
   delta sign when no timeframe clears the floor but the reads are complete, instead of BALANCED /
   NEUTRAL. Smallest diff. Weakens the spec's "never treat returns_points = n/a as flat-zero" guard,
   so it needs care that it does not manufacture direction from noise.
3. **Let a NEUTRAL leg abstain rather than veto.** Change `fuse_flow_vote` so a present-NEUTRAL leg
   does not collapse a coherent sibling. This contradicts the explicitly documented "all present legs
   must agree" doctrine, so it is a doctrine change, not a bug fix.
4. **Do nothing and revert to LLM briefs**, accepting that the mechanization sprint has not reached
   parity. Reversible in one env var.

Options 1 and 2 are testable offline before any deploy: replay the stored `staging_specialist_findings`
ctx through the classifier and count how many cycles would have produced a directional vote. That
measurement should come before the ruling, and it does not touch production.

### A neighbouring ruling already exists, and it is NOT any of the four above

`docs/tape-svi-sprint-2026-08-06.md:52` rules A, B and C: "take the bolded option in each row". Three
of those rows touch this surface, and all three are still unapplied in the tree:

- **A2**, "Keep `COHERENT` required for continuation?", ruled **(b) lower the bar to 'not
  INTERNAL_DISAGREE'**. This is the CONSUMER: `flow_agreement == "COHERENT"` at
  `mech_directive.py:824` and `:831`, the two continuation arms of `_select_regime`.
- **A3**, degraded SVI, ruled **(c) let SVI alone pass through in a degraded-but-usable state**.
- **A4**, `volume_profile`, ruled **(b) drop it from the six and re-weight**.

A2 is easy to mistake for option 3 above and it is not the same change. Option 3 rewrites the
producer, `fuse_flow_vote`'s "all present legs must agree" invariant, which feeds `dimensions_aligned`,
`alignment_score` and every consumer of the vote. A2 rewrites two lines in one consumer and leaves the
invariant standing. Option 3 is unruled; A2 is ruled.

**All three are now first-class Phase 10 items** in `docs/work-inventory.md` (operator, 2026-08-11;
D186), each with its own code sites, effort and sequencing. **The four options above are still
unruled**, and promoting A2 does not rule any of them.

**A2 alone cannot fix the symptom in this document.** `_select_regime` is "evaluated only when NO
WAIT-class rule fired" (`:812`), and R3 (`:531`) and R6 (`:568`) are WAIT-class and sit in front of it.
Lowering the continuation bar changes the outcome only for cycles that already survive R1 to R8. It is
worth applying on its own ruling, and it is not a substitute for ruling this one.

## Not measured

- Whether ES and NQ are over-floored relative to their own tape (see the caveat above).
- Whether `options`, BALANCE on 27 of 27 in the 08-06 window, is structurally dead like
  `volume_profile`.
- What the emitted signal RATE would become under each candidate fix. This is the number that decides
  whether a fix is safe to ship, and it is exactly what the offline replay above would produce.
  **The replay is BLOCKED as of 2026-08-11.** The Docker engine returns 500 on `/version`, and both
  `localhost:5432` and `localhost:4222` fail a TCP connect, so the stack is down and
  `staging_specialist_findings` is unreachable. The blocked command is the replay's DSN connect to
  `postgresql://booksmart:***@localhost:5432/booksmart`. Recovery is `wsl --shutdown` followed by a
  Docker Desktop restart, which is a full-stack outage and therefore the operator's call, not a probe
  a session may run on its own.

## Operational note, same session

At 12:39:49Z on 2026-08-11 the entire stack restarted: all eight containers show a fresh `StartedAt`
against a `Created` of 28 hours (products) and 2 weeks (timescale), and `RestartCount` is 0, so this
was the engine bringing them back rather than a restart-policy loop. The Docker API returned 500 on
`/version` and `/containers/{id}/json` while it happened. This matches the recorded wedge signature.
It is not the cause of anything above (the directive pattern is 6 days old and spans many restarts),
but it is a live-stack outage and the specialists' warm-up gates re-arm on every one.
