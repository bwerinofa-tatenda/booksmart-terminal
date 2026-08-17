# Gate 2, Fable leg: F1 + B1 + M1 on `fuse_flow_vote` (base 34e409c)

```
STATUS: in progress
LAST UPDATED: skeleton created, nothing investigated yet
LEGS: fable: blind review pending (this file IS the fable leg; an opus leg runs in parallel and is not my concern)
CONFIRMED: none yet
OUTSTANDING: verify tree == 34e409c for scope; read fusion.py, tests, config, repository, mech_* files;
  enumerate the flow-leg state/bias space with a driver script; attack the M2 replay method; compare the
  skill prose draft to shipped behaviour and sweep skills/{gc,es,nq}/trader_expert.md for the repealed rule;
  re-check every gate-1 finding for real closure; run pytest + ruff; mutation-check the load-bearing tests
  against a mutated COPY of the package (no source edits).
```

Subject: two rules in `src/booksmart/ai/specialists/fusion.py::fuse_flow_vote` and their pins.
F1 (694dda7): healthy PRESENT flow leg with NEUTRAL bias abstains instead of vetoing; COHERENT means at
least one directional present leg, none opposing. B1 (a068e99): counter-state legs (cumulative_delta
DIVERGENT, svi ABSORBING) neither abstain nor carry a lone vote. M1 (same commit): render-only config
retired, dead arm deleted, `flow_emerging_enabled` kept as both-on rollback hatch.

Verdict: not yet reached.
