# Stand-aside F1/B1/M1 - gate 2, OPUS leg

```
STATUS: in progress
LAST UPDATED: file created, before any investigation
LEGS: opus: blind review pending / fable: dispatched by the caller in parallel, not visible to this leg
CONFIRMED: none yet
OUTSTANDING: everything. Next: read fusion.py whole, then mech_dimensions.py to
             enumerate the (state, bias) space the two-clause rule must cover.
```

Base commit under review: `34e409c`. Working tree equals that commit for every file in scope.

Council shape: this file is the OPUS leg only. A FABLE leg runs in parallel on the identical
scope and is written elsewhere. Neither leg saw the other.

## Scope

- `src/booksmart/ai/specialists/fusion.py` (whole file)
- `tests/ai/test_fusion_flow_collapse.py`
- `tests/ai/test_mech_directive_flow_seam.py`
- `tests/ai/test_fusion_alignment.py`
- `src/booksmart/config.py:349-372`
- `src/booksmart/signals/repository.py` (`_FLOW_DOCTRINE`)
- `src/booksmart/ai/mech_directive.py`, `src/booksmart/ai/mech_inputs.py`
- `src/booksmart/ai/mech_dimensions.py`
- `docs/standaside-f1-m2-replay-2026-08-17.md`
- `docs/standaside-f1-skill-prose-draft.md`
- `docs/standaside-f1-gate-opus.md`, `docs/standaside-f1-gate-fable.md`
- `tasks/standaside-fix-plan-2026-08-17.md`

(Sections below are appended as the review proceeds.)
