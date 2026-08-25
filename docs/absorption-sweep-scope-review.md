# Absorption / sweep sprint - SCOPE review (`trace-to-request`)

```
STATUS: in progress
LAST UPDATED: two findings verified and written (M1 Phase 1 pre-step test, X1 Phase 3
  deploy-ordering); four candidate findings refuted and recorded
CHECKED: full path-scoped diff (10 code/test/config files) read hunk by hunk and each hunk
  traced; tasks/absorption-sweep-fix-plan.md whole; docs/absorption-sweep-audit-2026-08-25.md
  whole; work-inventory D391-D396 and DE-25..DE-29 whole; ledger 8.18/8.19 whole; the vale
  commit b4c9c652 (scoped to sprint-authored lines only, forward-only respected);
  .gitignore hunks attributed by commit; bias_tracker producer->consumer path traced through
  context_engine.get_recent_sweeps -> orchestrator ctx -> evaluate_trigger; Trigger grammar
  (no side field, so audit rec 5's "and side" is honestly refuted); RATIO path's
  one_sided=True justified by sweep_ratio_threshold 0.70 => share > 0.85 > 0.60;
  tests/fixtures/golden_config_gc.json confirmed UNTOUCHED; 120 scoped tests pass;
  live config bind mount and deployed image measured from inside the containers.
CONFIRMED: M1 (Missing: Phase 1 pre-step's producer->evaluator test never shipped),
  X1 (Misread: Phase 3's deploy-ordering constraint, new bands live on the mount against an
  image with none of the new code - measured).
OUTSTANDING: red-first ordering check for Phase 3 (9d3315c4 looks like one commit carrying
  both the band change and its gate change); ruff --no-cache attribution; final sweep for
  Unasked hunks; counts and verdict.
```

Axis: **scope only**. Not a defect review. A separate two-model defect council runs concurrently
on the same diff; findings here are deliberately not ranked against that one, and where a finding
below also has a defect reading I say so rather than argue it on that axis.

Base: `0d7738df`. HEAD at dispatch: `29422c60`. HEAD when this review ran: `eff073bb`.
Diff built path-scoped; the parallel episode / volume-profile commits are excluded.

---

## Missing

### M1 [judgement call: no, this one is a clear miss] The Phase 1 pre-step's test was never written

**Request line (tier 2, `tasks/absorption-sweep-fix-plan.md:317-320`, Phase 1):**

> "Pre-step: verify `one_sided` survives the context adapter into `ctx['absorption_sweeps']`
> entries (producer `detector.get_recent_sweeps` includes it; confirm `registry.py:261` and
> the mech_inputs reconstruction pass it through—grep, **then a test asserting the field is
> present in the dict the evaluator sees**)."

**What shipped.** The three new tests in `tests/test_bias_tracker.py:236-270` build the dict by
hand:

```python
def _sweep(*, one_sided: bool, price: float = 3310.5) -> dict:
    """One ``ctx['absorption_sweeps']`` row (``detector.get_recent_sweeps`` shape)."""
    return {
        "detection_method": "IMPACT",
        "price_level": price,
        "one_sided": one_sided,
        ...
```

The shape claim is made in a **docstring**, not by a test. `grep -rn "one_sided" tests/` returns
no assertion anywhere in the suite that `get_recent_sweeps` output, or a built context, carries
the key. `tests/test_context_engine_sweeps.py:65-72` builds context and asserts
`detection_method` only.

**Why the pre-step exists and why the gap matters on the scope axis.** The new filter is
`if sw.get("one_sided") is not True: continue` (`src/booksmart/signals/bias_tracker.py:604`),
which fails **closed**. The producer half is fine today - I traced it:
`context_engine.py:140` calls `detector.get_recent_sweeps`, which emits `"one_sided": e.one_sided`
at `detector.py:746`, and `orchestrator.py:1554` hands that same `ctx` straight to
`BiasStatusTracker.evaluate`. So the plan's *grep* half is satisfied in fact. What is absent is
the artifact the plan named to keep it satisfied: a single rename or trim of the
`get_recent_sweeps` projection turns every live SWEEP trigger off, silently, and 120 green tests
would not notice. The plan asked for that guard by name and it is not in the diff.

**Suggested close:** one test that resolves the row through `get_recent_sweeps` (or
`ContextEngine.build_context`) and asserts `"one_sided"` is present in the dict, rather than
constructing the dict in the test.

---

## Unasked

_(pending final sweep)_

---

## Misread

### X1 Phase 3's ordering constraint was read as "commit now, deploy later"; the state it was written to prevent is live right now

**Request line (tier 2, plan, Blast radius / process constraints):**

> "`config/templates/*.yaml` is the live bind mount: an Edit is inside the running containers
> instantly, cached until each process restarts. ... **Phase 3 lands AFTER the Phase 1-2 image
> deploys, or in the same deploy.**"

and again at Phase 3:

> "Timing: **edit templates immediately before the Phase 2 deploy** so one restart picks up code
> and bands together."

**The two honest readings.**
1. *Edit the templates at the moment of deploy*, so the window in which the mount and the image
   disagree is minutes. This is what "immediately before" and "in the same deploy" say.
2. *Commit the templates whenever Phase 3 is reached, and let the deploy pair them later.* This is
   what shipped: `9d3315c4` landed the templates, and the plan's `NEXT` then gates the deploy on
   an open-ended council verdict ("AFTER the verdict: act on blockers, then deploy").

Reading 2 shipped.

**Measured, not reasoned** (2026-08-25, from inside the running containers):

```
docker inspect booksmart-booksmart-1 --format '{{range .Mounts}}...'
  C:\...\booksmart-terminal\config -> /app/config          (all three product services)

docker exec booksmart-booksmart-1    grep -n band_ticks /app/config/templates/gc-default.yaml
  12:  break_band_ticks: 40
  13:  hold_band_ticks: 6
docker exec booksmart-booksmart-es-1 grep -n band_ticks /app/config/templates/es-draft.yaml
  14:  break_band_ticks: 13
  15:  hold_band_ticks: 2

docker exec booksmart-booksmart-1 \
  grep -c '_is_one_sided\|_apply_cooldown' /app/src/booksmart/indicators/absorption/detector.py
  0                       <-- the deployed image has NONE of the Phase 2 code

docker image inspect booksmart-booksmart --format '{{.Created}}'
  2026-08-24T11:17:13Z    <-- built before every sprint commit
```

So the containers are running **old detector code against new bands on disk**. The bands are read
once and cached, so the currently-running processes still hold 5/3, 3/2 and 12/8 - but any product
process restart pairs `break_band_ticks` 40 / 13 / 95 with the *legacy* emission logic: the
adverse-mixed IMPACT branch still present, no one-sidedness gate, per-price cooldown, and the
`_retry_anchor` `is None` dead code. That is neither the pre-sprint behaviour nor the designed
post-sprint behaviour, and it is exactly the pairing the plan's timing sentence exists to forbid.

**This is not hypothetical.** `booksmart-watchdog-1` is running, `scripts/docker_autoheal.ps1`
fires on a five-minute Scheduled Task, and the three product containers already show independent
uptimes (`booksmart-booksmart-1` Up 16 hours against Up 20 hours for ES and NQ), so a lone product
restart is a thing that demonstrably happens on this host.

**Why the ordering check that WAS run does not cover it.** D392 records: "The live-bind-mount
ordering check was run from inside the containers rather than reasoned: the deployed image parses
all three edited templates and still imports `booksmart.ai.specialists`, so a restart is safe."
That is the AGENTS.md check, and it answers *will the container crash* - the 2026-08-14 incident's
question. The plan added a stricter, sprint-specific constraint on top of it about *pairing bands
with the code that interprets them*, and that one was not checked and is not met. D392's
reversibility column notes the caching mechanism but frames it as safety ("take effect on the next
process start and not before") rather than as the open window it is.

**Not recorded as an amendment.** The plan's `STATUS` discloses the *state* ("Phases 0-3 COMPLETE -
council dispatched, deploy pending its verdict") but nowhere records that the Phase 3 timing
constraint is therefore unmet, why that is acceptable, or what mitigates it. Every other deviation
in this sprint was recorded in place (P0.2's two corrections, the dropped criterion 2, the
`and side` refutation); this one was not.

**Suggested close, and it is a record change plus a choice, not a code change:** either revert
`9d3315c4`'s three template hunks until the deploy is imminent, or write the deviation into the
plan with the mitigation - which on this host means naming the restart exposure explicitly and
saying whether the autoheal task is disabled for the window. The council leg will very likely
raise the same fact as a deploy hazard; it is reported here because the plan's own instruction is
part of the request and what shipped reads it differently.

---

## Refuted (candidates that did not survive)

Recorded so a resume does not re-investigate them.

| # | Candidate | Why it was refuted |
|---|---|---|
| R1 | Audit rec 5 asked to filter `_eval_sweep` on `one_sided` **and side**; only `one_sided` shipped | The plan refuted the side half in writing at Phase 1 ("Trigger tokens carry no direction, so no side match is possible"). Verified against the grammar: `Trigger` (`bias_tracker.py:96-109`) has `type / value / price / role / op / threshold` and no side, and the SWEEP token's `value` carries the detection method. A side filter is not constructible. Recorded amendment, not a miss. |
| R2 | Criterion 1 ("post-fix sweeps are 100% one-sided") is not a gate property, because `_check_ratio_exit` hardcodes `one_sided=True` (`detector.py:371`) without calling `_is_one_sided` | Arithmetic refutes it. RATIO requires `volume_delta_ratio > sweep_ratio_threshold` = 0.70, and `_volume_delta_ratio` is `\|buy-sell\|/total` (`detector.py:669-672`), so share = `(1+ratio)/2 > 0.85`, strictly above `min_one_sided_ratio` 0.60. The RATIO label is true by construction. |
| R3 | Audit root-cause #1 ("promotion has no one-sidedness requirement") has no shipped change | It does, by a different mechanism: Phase 2c / D394 unblocks the adaptive trigger floor, which is exactly promotion selectivity, and the audit's own rec 3 is that fix. Chain link 1 is addressed at the trigger rather than at sidedness, and DE-27 gates whether it worked. |
| R4 | Plan 2a says a mixed break "emits nothing—fizzle"; the code leaves the candidate PENDING and only fizzles at the deadline | Both are honest readings of "fizzle with new counted reason `mixed-break` in `_record_fizzle`", and the eventual disposition IS that fizzle. The pending choice is spelled out in D391 ("leaves the candidate PENDING rather than resolving it"). Checked the leak too: a still-mixed candidate cannot reach HELD, because `_finalize` routes `not one_sided` to `_record_fizzle` (`detector.py:444-451`). |
| R5 | Audit rec 6 (RATIO: reorder before IMPACT, or delete) does neither | Closed by record, and the record is unusually strong. Plan 2d keeps it with a stated reason; D395 carries the three causes of silence and says only one is now false; DE-29 forces the count after the soak with "a count of zero is a decision, not a null result". Half of rec 6's own first branch (widen the hold-to-break gap) did in fact ship, via Phase 3. |

---

## Counts and verdict

_(pending)_
