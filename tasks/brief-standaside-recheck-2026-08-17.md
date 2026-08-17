# The stand-aside briefs, re-measured after the 08-16 redeploy

Re-measurement 2026-08-17, prompted by the operator: the 03:00 SAST GC brief printed the fixed
stand-aside hypothesis right after two long-side regime-watch advisories, so did the mech sprint
land, did the specialists sprint land, and is the signals pipeline affected? All probes below ran
against production through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb
psql -U booksmart -d booksmart`. Nothing was changed; every candidate fix on this surface makes the
system more active and is operator-gated.

## Verdict

Both sprints are deployed and the specialist one is measurably working. The briefs are not stale;
they regenerate hourly with fresh evidence and levels, and the hypothesis block is constant because
it is the fixed template sentence for `regime=BALANCE` and the directive is BALANCE/WAIT on 23 of
24 cycles since the redeploy. The bottleneck moved exactly where
`tasks/mech-input-path-diagnosis-2026-08-11.md` predicted: the legs are now healthy and present,
and they vote NEUTRAL, so fusion reads INCONCLUSIVE instead of WARMING and the directive still has
no open door to a directional regime. The signal path is gated by the same directive, not
separately broken, and it emitted twice on 08-14 when the inputs lined up.

## Deploy state, measured

- Product image built `2026-08-15T06:03:21Z`; the last relevant code commit `47e22aa` (svi gate
  token) is 05:24Z, so it is inside. Product containers recreated `2026-08-16T22:04:57Z` from that
  image; the three 22:05Z CATCH-UP briefs are its startup.
- In-container md5 vs the tree: `mech_directive.py`, `options/engine.py`, `prompt_builder.py`,
  `specialists/fusion.py`, `signals/repository.py` identical. `mech_dimensions.py`,
  `context_engine.py`, `orchestrator.py` differ only by `5ac44a5` (comment-only emoji strip,
  committed 08-16 21:37Z, after the build). Nothing functional is undeployed.
- `alembic_version` is `0034`, past the 0028 fusion-INSERT hazard.
- Env on the GC container: `AI_BRIEF_MODE=mech`, `AI_MECH_DIMENSIONS_ENABLED=true`,
  `AI_MECH_CANDIDATE_ENABLED=true`, `AI_SPECIALIST_ENABLED=false`.

## The briefs are live, not frozen

29 market briefs per product in 72h, latest 05:00Z today, zero rows in `brief_failures`. Content
md5 differs on every hourly brief; lengths move (GC 943 to 1048); VAH moved 4444.0 to 4466.0
between H01 and H05. Only the PRIMARY HYPOTHESIS and ALTERNATIVE blocks repeat, and their P values
(0.30 / 0.40 / 0.25) are the BALANCE-regime constants from `mech_directive.py`, not a computation.

## The specialist sprint is visibly working

GC findings over the 40h window (n=8 cycles per key): `large_trades` 0 degraded, `svi`,
`cumulative_delta`, `liquidity`, `options` 1 of 8 each (the post-restart warm-up cycle),
`volume_profile` 8 of 8 `developing_va_disabled` by design. Against the 08-06 baseline (GC 45.1%
overall, svi 48.1%, options stuck `no_own_input`) that is the T20 hedging restore and the svi
warm-up fix landing. ES svi is the exception: 8 of 8 degraded (warmup), which is the known
reconnect-churn blocker, the A3/T18 surface, not a regression.

## Why the verdict is still stand-aside

- Directives since the redeploy: ES 8/8, GC 8/8 BALANCE; NQ 7 BALANCE + 1 COILING. All
  NEUTRAL/WAIT. Rules fired: none on 16 of 24; GC fired R6 on 4.
- Flow vote: every panel NEUTRAL. ES 8/8 WARMING (svi degraded); GC 7 INCONCLUSIVE + 1 WARMING;
  NQ 5 WARMING + 3 INCONCLUSIVE. Healthy legs voting NEUTRAL is the INCONCLUSIVE case.
- `cumulative_delta` state is BALANCED on every healthy cycle on all three products; the p95 floor
  clear rates (ES 0.29%, NQ 0.69%, GCZ6 3.11% of 5m windows) are unchanged and unruled.
- The continuation doors still require `flow_agreement == "COHERENT"` at `mech_directive.py:824`
  and `:831`; A2 (ruled 08-06, lower the bar to not-INTERNAL_DISAGREE) is not in the tree.

## The regime-watch contradiction, reproduced on today's tape

GCZ6 in `regime_transitions`: WATCH-grade DRIFT_UP advisories sent 00:19Z (30m) and 00:31Z (1h),
which are the two long-side notifications the operator saw before the 03:00 SAST brief; TRENDING_UP
escalations 00:31Z, 00:46Z, 01:09Z; an ALIGNED advisory 01:06Z. The 01:00Z directive: BALANCE,
WAIT. This is the 08-06 finding unchanged: the transition detector feeds Telegram advisories and
the TRANSITION_ALIGN emission score only; `_select_regime` has no input that lets a price trend
confirm a direction, it can only veto via the reversal gate.

## The signal path is the same gate, and it works when the gate opens

`signal_attempts` runs every 10 minutes on all three products (46/41/45 in 48h), all declined
`MECH_WAIT` plus 6 `MECH_BIAS_INVALID`. On 08-14 02:10Z and 02:40Z the chain went directional end
to end on GCZ6: `ai_provider=mech`, `ai_model=mech-directive-v1`, regime CONTINUATION_DOWN, bias
SHORT, conviction WEAK, emitted as SHORT/LOW (`140826ASIA1`, `140826ASIA2`), both
lifecycle-tracked (ASIA1 target 1 hit then stopped; ASIA2 targets 1 and 2 hit then stopped). So
the emission plumbing is fine; the directive goes non-WAIT roughly once or twice a week on GC and
has not yet on ES or NQ. Telegram delivery of those two was not verifiable from here (the product
containers were recreated 08-16, so 08-14 logs are gone); if the signal thread shows nothing for
Friday 04:10/04:40 SAST, that is a delivery defect to chase separately.

## What is pending on this surface, and who owns it

⚠️ **The first two bullets below were stale when written and are corrected by
`tasks/standaside-fix-plan-2026-08-17.md`, which supersedes this section.** A2 was CLOSED
INEFFECTIVE on 2026-08-12 (D191, addressable population at most 7 in 1,095) and stays closed even
though its revisit trigger has now fired; A3 was KILLED by operator ruling on 2026-08-13 (no
degraded-but-usable state exists; warmup is T5's, stale_clock is T23). ES's exit from WARMING runs
through T24 then T5, not through A3.

- ~~**A2** (continuation bar to not-INTERNAL_DISAGREE): ruled 08-06, Phase 10 item (D186), unapplied.~~
- ~~**A3** (degraded svi passes through in a usable state): ruled, sequenced behind T7/T11; it is
  what ES needs, since ES exits WARMING before any doctrine change can matter.~~
- **Delta floor options 1 to 4** (`mech-input-path-diagnosis-2026-08-11.md`): unruled. Options 1
  and 2 are refuted by the sign-noise measurement; the BALANCED-vs-DEFER variant leans supported
  and is untested; recalibration is T1-gated.
- **Price trend as confirmation**: no ruling exists; it is the direct fix for the regime-watch
  contradiction and would need its own design pass.

Every one of these makes the system more active on the live emission path, so none was applied
here.
