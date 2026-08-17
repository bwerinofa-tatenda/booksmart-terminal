# Stand-aside F1 final gate, Opus leg

```
STATUS: in progress
LAST UPDATED: exhaustive old-vs-new matrix RUN (192 flag x shape combinations, 36 changed);
  live flag values read from inside all three containers
LEGS: opus: blind review IN PROGRESS, findings not yet written in full.
      fable (leg 2): dispatched by the caller in parallel, not visible to this leg.
CONFIRMED (evidence captured, findings not yet drafted):
  - live config: flow_emerging_enabled=False, flow_emerging_counts_lone_leg=False,
    specialist_enabled=False, mech_dimensions_enabled=True, brief_mode=mech,
    mech_candidate_enabled=True  (read from booksmart-booksmart-1 via load_ai_config)
  - matrix: at the LIVE flag setting 12 of 48 two-leg shapes change, ALL
    INCONCLUSIVE/0 -> COHERENT/+-1. WARMING, INTERNAL_DISAGREE, degraded-CVD and
    all-flat are byte-identical.
  - with BOTH flags ON the change is a complete NO-OP (lone_leading_leg intercepts
    exactly the shapes whose COHERENT verdict moved).
  - an EXHAUSTED lean (svi ABSORBING) beside a flat healthy sibling is now
    COHERENT/+-1 where it was INCONCLUSIVE at every flag setting before.
OUTSTANDING: mech_dimensions svi / cumulative_delta classifier reachability;
  mech_directive R3..R8 and the WAIT class; dimensions_aligned consumers; repository
  flow_vote blob + EMERGING A/B; render path; frontend/ws consumers; test-strength
  audit of the six updated tests; unmutated branches.
```

DISPATCH SHAPE: model `claude-opus-5[1m]` (Opus 5, 1M context), thinking effort `max`, read-only.
This is leg 1 of a two-leg council; leg 2 is Fable 5 at max, dispatched in parallel by the caller on
the same scope. This file records leg 1 only. The caller consolidates.

SCOPE: commits `1b9e293` (red tests) and `694dda7` (implementation) on `main`. All line citations are
against those revisions unless stated otherwise.

## BLOCKERS

(pending)

## MAJORS

(pending)

## MINORS

(pending)

## VERDICT

(pending)
