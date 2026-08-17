# Stand-aside fix F1: final adversarial gate, Fable leg

```
STATUS: in progress
LAST UPDATED: skeleton created, nothing investigated yet
LEGS: fable (this file): blind review pending
      opus: parallel leg dispatched by the caller, never visible to this leg; consolidation is the caller's third step, not this file's
CONFIRMED: none yet
OUTSTANDING: everything: read commits 1b9e293 and 694dda7, fusion.py at those revisions, downstream consumers (fuse_panel, mech_inputs, mech_directive, repository, render, frontend), the six updated and two deleted tests, run suite and ruff, write findings
```

**Dispatch shape:** model `claude-fable-5` (Fable standing in for Codex per operator ruling 2026-08-16), effort max, read-only, one leg of a two-leg parallel council. This leg is blind to the Opus leg by construction.

**Scope:** exactly two commits on `main`:
- `1b9e293` test(fusion): pin the healthy-flat-leg abstention (red tests, committed alone)
- `694dda7` feat(fusion): let a healthy flat leg abstain from the flow vote

(report body follows as findings survive verification)
