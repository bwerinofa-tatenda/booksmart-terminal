# Brief model switch to DeepSeek V4.1 Flash, 2026-09-23

## CONTRACT

**FROZEN:** 2026-09-23

Go in words, 2026-09-23: "cool these seems like minor changes, lets apply these quick fixes /
continue", on items 1 and 2 of `docs/narrative-flash-replay-2026-09-23.md` "What the switch to Flash
has to carry".

Deliverables:

1. `_deepseek_reasoning_effort` returns the configured effort for `deepseek-flash`, so the brief
   call runs at the `high` effort the replay measured. Red test first, then the fix.
2. `AI_BRIEF_MODEL=deepseek-flash` in `.env.prod`, live in the three product containers.

Checks that decide done:

- `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
  pass, output shown.
- Mutating the fix back makes the new test fail.
- Inside `booksmart`, `booksmart-es` and `booksmart-nq`: `load_ai_config().brief_model` is
  `deepseek-flash`, and `_deepseek_reasoning_effort('high', 'deepseek-flash')` is `high`.

Anti-goals: no change to `AI_NARRATIVE_ENABLED`, the narrative system prompt, the wall guidance,
`max_tokens`, or the fallback list. Item 3 (`max_tokens` headroom) is not in this go.

## STATUS

- **STATUS:** in progress
- **LAST UPDATED:** 2026-09-23T08:08Z
- **DONE:**
  - `301faa5a` red test: 2 failed, 25 passed, the `deepseek-flash` request body carrying no
    `reasoning_effort`.
  - `12d05717` green fix: 27 passed.
  - Mutation, 2026-09-23: dropping the `deepseek-flash` clause fails the two new tests (2 failed,
    25 passed); widening to `startswith("deepseek-")` fails the four non-v4 tests (4 failed, 23
    passed). Both restored with `git checkout`, fix confirmed at `providers.py:149`.
  - `ruff check --no-cache src scripts tests`: all checks passed.
- **NEXT:**
  - Full suite running in the background, output in the session scratchpad `full_suite.txt`.
  - `opus-code-reviewer` dispatched 2026-09-23T08:15Z. Report path
    `docs/brief-flash-switch-review-2026-09-23.md`. Reviewing `301faa5a..12d05717`, so cite lines
    with `git show 12d05717:<path>`. Scope: `providers.py` `_deepseek_reasoning_effort`, its caller
    in `DeepSeekProvider.generate`, the brief attempt chain in `orchestrator.py`
    (`_build_attempt_chain`, `PROVIDER_ALT_MODELS`), and the test file. Check for a leftover:
    `ls docs/brief-flash-switch-review-2026-09-23.md`.
  - Then the anchored `sed -i` on `AI_BRIEF_MODEL` in `.env.prod`, and `scripts/deploy.ps1`.
- **DECIDED:**
  - I implement the one-line fix directly rather than through an opencode leg: the brief would be
    longer than the change, as with D586.
  - Review need check: needed, because the change reaches the running system. Scope is
    `providers.py` `_deepseek_reasoning_effort`, its caller in `DeepSeekProvider.generate`, and the
    test file. One `opus-code-reviewer` pass, before the deploy.
  - The `.env.prod` write is a staged deploy. It fires on the recreate `scripts/deploy.ps1` does,
    and moves every LLM brief (narrative, market, daily, weekly) to `deepseek-flash`. It stays
    staged on `watchdog` and `rithmic-bridge`, which read no brief setting.
  - The fallback list stays as it is. After three `deepseek-flash` attempts the chain tries the two
    Nemotron OpenRouter entries, then `deepseek-v4-pro`, `deepseek-v4-flash` and `deepseek-chat`.
- **OPEN:** none.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| Production drops the effort for `deepseek-flash` | mechanism | `providers.py:149`, `startswith("deepseek-v4-")` | 2026-09-23 |
| `deepseek-flash` accepts `reasoning_effort` `high` | measured | replay `results.json`: 50 of 50 Flash calls sent `high`, served as `deepseek-flash`, zero `"error"` keys | 2026-09-23 |
| Production brief effort is `high` | measured | `load_ai_config().brief_reasoning_effort` in all three product containers | 2026-09-23T08:07Z |
| No compose file pins an `AI_BRIEF_*` key | measured | Grep `AI_BRIEF\|AI_NARRATIVE` over `*.yml`: no match | 2026-09-23 |
| `.env.prod` has LF line endings, so `sed -i` keeps them | measured | `grep -c $'\r' .env.prod` returned 0 | 2026-09-23 |
| Nothing is staged in `.env.prod` today | measured | file written 2026-09-22T11:41:02Z, every product container started later | 2026-09-23T08:05Z |
| The brief chain falls back to Pro after Flash | mechanism | `orchestrator.py` `_build_attempt_chain`, `PROVIDER_ALT_MODELS["deepseek"]` | 2026-09-23 |
