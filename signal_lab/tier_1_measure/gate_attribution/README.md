# Gate Attribution

**Status:** shipped

**Status notes:** Implemented in `src/booksmart/ai/orchestrator.py` via `_FAILED_GATE_RE` regex and `_extract_failed_gate` function. Contract enforced in `skills/trader_expert.md` and tested in `tests/ai/test_no_signal_attribution_parse.py`.

## Problem

When the micro model emits NO SIGNAL, it currently says (per `@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\prompt_builder.py:144`):

> "If no clear setup exists, state 'NO SIGNAL' with reasoning about which frameworks are missing or conflicting."

This is **free-form prose**. We cannot machine-extract the failing gate, which means the `attempt_counter`'s `failed_gate` column stays empty for the most informative outcome. The audit's question — *which gate is the actual chokepoint?* — stays unanswered.

## Scope

Add a strict output contract for NO_SIGNAL responses. The model already produces `<analysis>` walking through every gate; we are asking it to surface the final failing gate as a structured token at the start of its NO_SIGNAL output.

## Contract

When the model produces NO SIGNAL, the **first line** of the post-`</analysis>` output must match this regex:

```
^NO\s+SIGNAL:\s+GATE_(1|2|3|4|4b|5|6|7|8|PERSISTENCE)(\s+\+\s+GATE_(1|2|3|4|4b|5|6|7|8|PERSISTENCE))*\s+—\s+.+$
```

Examples:

```
NO SIGNAL: GATE_4b — TRENDING_LONG with 3-of-4 SVI degradation signals; no continuation cross-indicator
NO SIGNAL: GATE_3 — only OFI and delta confirm; SVI in DRIFT_NEUTRAL; no SESSION frame at >=0.20 fill
NO SIGNAL: GATE_6 + GATE_2 — no Liquidity Targets in proposed direction; supporting frames all TACTICAL
NO SIGNAL: PERSISTENCE — no SESSION or STRUCTURAL frame supporting LONG direction
```

If the model has not run `<analysis>` to completion and cannot attribute a gate, it must emit `NO SIGNAL: GATE_UNKNOWN — <reason>` (which the counter will surface as a contract-violation alert).

## Files touched

- Modified: `skills/trader_expert.md` — add a "NO_SIGNAL Output Contract" subsection under `## Output Format` describing the regex and listing 3–5 worked examples. Add to the in-prompt reminder at the bottom of the file.
- Modified: `src/booksmart/ai/orchestrator.py::_parse_signal_response` — extract `failed_gate` from the first line when `signal_type == NO_SIGNAL`; populate `signal["failed_gate"]` so `attempt_counter` can persist it.
- Modified: `tests/ai/test_micro_skill_contract.py` — add a test asserting the contract subsection is present with the regex pattern and at least one worked example.
- New: `tests/ai/test_no_signal_attribution_parse.py` — parser round-trip tests for valid + invalid examples.

## Tests

- `test_no_signal_contract_section_present` — contract section exists in `trader_expert.md`
- `test_no_signal_examples_present` — at least three example lines visible in the skill
- `test_parser_extracts_single_gate` — `_parse_signal_response("NO SIGNAL: GATE_4b — ...")` → `failed_gate == "GATE_4b"`
- `test_parser_extracts_multi_gate` — `"NO SIGNAL: GATE_6 + GATE_2 — ..."` → `failed_gate == "GATE_6+GATE_2"` (or list — design choice noted)
- `test_parser_handles_unknown` — `"NO SIGNAL: GATE_UNKNOWN — ..."` → `failed_gate == "GATE_UNKNOWN"` and counter flags contract violation
- `test_parser_handles_legacy_freeform` — older `"NO SIGNAL because foo"` lines parse with `failed_gate == None` and do not raise

## Definition of Done

1. `trader_expert.md` contract subsection lands; contract tests pass.
2. Parser populates `failed_gate` in the signal dict on NO_SIGNAL paths.
3. `attempt_counter` writes meaningful `failed_gate` values for ≥ 90% of NO_SIGNAL rows in a one-week live capture.
4. Ruff + targeted tests pass.

## Dependencies

- Independent of `attempt_counter`. Can ship first or in parallel. Counter's `failed_gate` column is `null`-tolerant.

## Out of scope

- Adding a second LLM call to "extract the gate." This must be a parse, not a generation. If the model can't produce the structured token, that's a contract violation we want surfaced, not papered over.

## Status notes

Shipped. Contract enforced in `skills/trader_expert.md`, extraction via
`_FAILED_GATE_RE` in `src/booksmart/ai/orchestrator.py`, and tested in
`tests/ai/test_no_signal_attribution_parse.py`.
