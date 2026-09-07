# Prompt-audit fixes, 2026-09-07

Applying the findings of `docs/prompt-audit-2026-09-07.md` (operator: *"fix it all"*), plus the four
`ClaudeProvider` defects verified during the audit's discarded first pass.

```
STATUS: complete
LAST UPDATED: Part B fixed, mutated, gated, and recorded as D528
DONE:
  - baseline `PYTHONPATH=src python -m pytest tests -q` -> 7756 passed, 1 skipped, 26 deselected,
    230.33s. STOP condition "a test was already failing before your changes started" is clear.
  - `455cf15d` this progress log.
  - `91d59dea` Part A: F1, F2, F3, F4b, F4c, F5 applied across five files under `.claude/agents/`,
    plus the audit report updated to an applied record carrying the F4(a) reversal. Verified:
      * `yaml.safe_load` over `.claude/agents/*.md` -> **12 OK, 0 FAIL** (was 7 OK, 5 FAIL).
      * the F3 companion resolve returns
        `<cache>/openai-codex/codex/1.0.4/scripts/codex-companion.mjs` and the file exists.
      * `python scripts/vale_changed.py` -> **0 on changed lines** across 6 files (was 41).
  - `97439e82` Part B red, committed alone: 19 arms over `ClaudeProvider`, **13 failed, 6 passed**.
    The 6 are the `test_no_effort_means_no_thinking_block` arms, vacuous before the fix.
  - `acd10eb2` Part B green: the four defects plus `cache_control` and `cached_tokens`.
    19 passed.
  - `14509d0d` red, committed alone: a repo-wide guard that no file under `src/` or `scripts/`
    SENDS the retired `claude-sonnet-4-20250514`. Failed naming all five sites in
    `scripts/audit_pipeline.py`.
  - `72f29ee8` green: the audit probes stop naming retired ids, stop sending `temperature`, budget
    4096 rather than 64, and select the answer by block type.
  - **Mutation pass, 12 mutants at the seam `client.messages.create` sees and `AIResponse`
    returns. 12 applied, 12 killed, 12 reverted; clean-tree control 20 passed.** M11 (unknown
    effort passes through) is what makes the six previously-vacuous arms load-bearing.
  - Gates: `PYTHONPATH=src python -m pytest tests -q` -> **7776 passed, 1 skipped, 26 deselected,
    207.44s, exit 0**; `python -m ruff check --no-cache src scripts tests` -> **All checks
    passed!**; `python scripts/vale_changed.py` -> 0 on changed lines.
  - `7222462b` + `7521f51f` the D528 row in `docs/work-inventory.md`.
NEXT: nothing. No agent is running and no background job is outstanding.
DECIDED:
  - D528 allocated for this work (highest in `docs/work-inventory.md` was D527).
  - **F4(a) is REVERSED and the LAPSED Fable block STAYS.** See "Reversal" below.
  - Two Vale rules are suppressed inline in the audit report, scoped to the two blocks that quote
    the file under audit verbatim. Correcting quoted evidence would falsify it.
  - The provider sends NO sampling parameters. It accepts all four for the `BaseProvider`
    interface and deletes them, following the `AlibabaProvider` precedent at `providers.py:568`.
  - `_claude_text` RAISES when no text block comes back, rather than returning `""`. Same
    treatment as the empty-completion guard at `providers.py:86-90`, and for the same reason:
    it is what fires the orchestrator's retry and fallback chain.
  - `high` effort is NOT capped. The documented rule is `max_tokens >= 64000` for `xhigh` and
    `max` only, and a stricter invented rule would silently downgrade the brief path.
OPEN: nothing here. **One thing to measure after the next deploy, recorded in D528's third
  column rather than left as an open item**: the claude arm's configured effort stops being
  inert, so check the first post-deploy brief for truncation at `max_tokens=8192`. It fails
  loudly rather than silently if it does.
```

## Scope

**Part A — the five Claude-surface findings**, all in `.claude/agents/`:

| id | file | change |
|---|---|---|
| F1 | `opus-phase-reviewer.md:22` | skills resolve by name, not from a `.claude/skills/` path that does not exist |
| F2 | five definitions, line 3 | quote the `description:` value so the frontmatter parses |
| F3 | `opus-reviewer.md:86` | resolve the codex companion version instead of pinning `1.0.4`, and fail loudly on empty |
| F4b | `opus-reviewer.md:57-63` | drop "Step 1 used to read ..." archaeology, keep the rule |
| F4c | `opus-reviewer.md:141` | drop "which is what this step used to say", keep the contrast |
| F5 | `opus-reviewer.md:3` | drop the dated-ruling parenthetical from the routing description |

**Part B — four `ClaudeProvider` defects** in `src/booksmart/ai/providers.py`, red before green.

## Reversal: F4(a) is dropped, and the LAPSED Fable block stays

The audit proposed moving the `<details>` LAPSED Fable substitution block out of
`.claude/agents/opus-reviewer.md:45-55` and into `tasks/operator-rulings.md`, leaving a pointer.
**That is not applied.** Evidence found while applying it, and not read when the finding was
written: `tasks/operator-rulings.md:952-959` already rules on exactly this question.

> Its condition is now false, so nothing needs overruling and the Fable text does not get deleted
> either. It stays in the file marked LAPSED, with the condition that would revive it, because
> Codex has been unavailable once and can be again.

That is a recorded decision that deliberately placed the block, which the design principles carve
out by name: *"any `_enabled` flag or provider fallback that a decision-log entry deliberately put
there. To remove one of those, change the decision first."* It is also the shape the audit's own
keep list protects, and the finding lumped it with two genuine "used to read" narration sites when
it is a different thing: a dormant, clearly-marked standby configuration carrying its own revival
trigger is live contingency config, not a model-version fossil. F4 was Medium confidence, which is
the band where a fact like this turns the call.

F4(b) and F4(c) are unaffected and are applied. Both are narration of what the file previously
said, both sit next to the rule they explain, and the substance of (b) is already recorded at
`tasks/operator-rulings.md:968-972`, so nothing is lost by dropping the archaeology.

## Verification commands

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
python - <<'PY'   # twelve OK
import glob, io, yaml
for p in sorted(glob.glob('.claude/agents/*.md')):
    body = io.open(p, encoding='utf-8').read().split('---', 2)[1]
    try:
        yaml.safe_load(body); print('OK  ', p)
    except Exception as e:
        print('FAIL', p, e.__class__.__name__)
PY
```
