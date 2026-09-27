# Brief model switch to deepseek-flash: code review, 2026-09-23

- **STATUS:** complete
- **TOOLS:** Bash live. The probe wrote `probe-q7z3k9` to a uniquely named scratchpad file, Glob found it, and `git rev-parse HEAD` returned `12d057179b70...`, so it ran and stdout was readable. Every mutant below was **applied and run**, none only argued.
- **RANGE:** `301faa5a..12d05717` (red test `301faa5a`, fix `12d05717`). Lines are cited against `git show 12d05717:<path>`. `git diff --stat 12d05717 -- src/booksmart/ai/ tests/ai/` was empty, so the working copy matched on the day of review.
- **DONE:** diff read; providers.py, the orchestrator brief chain, and the test file read; name-gate grep over `src/`, `scripts/` and `frontend/src`; 5 mutants run on a `git archive` copy of `12d05717` in the scratchpad (the shared tree was never mutated); the chain built for both primaries; the replay `results.json` read.
- **NEXT:** none

## Verdict

**No blocker and no major.** The fix is correct and minimal, and nothing else in `src/` gates on a `deepseek-v4-` prefix or on the brief model's name. The new tests pin the behaviour at the request body and kill both mutants you named, plus one more. Two minor gaps: a mutant that rewrites the model name in the body survives the whole AI suite, and a substring mutant survives too, though that one does no harm in practice. Runtime behaviour with a `deepseek-flash` primary differs from Pro in one way only: the chain gains `deepseek-v4-pro` as a fallback entry.

## Findings, ranked

### F1. The body test does not assert the model in the payload, so a fix that aliases the model name passes. Minor.

- **Where:** `tests/ai/test_deepseek_reasoning_effort.py:142-153` asserts only `captured_payload["reasoning_effort"]`.
- **Scenario:** a fix written as `"model": "deepseek-v4-flash" if model == "deepseek-flash" else model` in `DeepSeekProvider.generate` (`providers.py:463`) sends effort `high` to the wrong model. Production would then run a model the replay never measured, which defeats the switch.
- **Evidence, applied:** mutant M4 (that exact line) gives `27 passed` on the test file and `1705 passed, 1 skipped` on `tests/ai` plus `tests/test_ai_providers_parsing.py`. Nothing in those files pins that DeepSeek sends the requested model verbatim. The gap predates this change, but the new test is the natural place to close it.
- **Fix, one line:** add `assert fake.captured_payload["model"] == "deepseek-flash"` to `test_body_sends_reasoning_effort_for_v41_flash`.

### F2. A substring mutant, `"flash" in model`, survives. Minor, close to taste.

- **Where:** `providers.py:149`.
- **Evidence, applied:** mutant M3 (`model == "deepseek-flash"` replaced by `"flash" in model`) gives `27 passed` on the file and `1705 passed, 1 skipped` on the AI suite.
- **Why only minor:** on every name the code uses today, M3 behaves the same as the fix. It would differ only for a future `*flash*` name that rejects the field. The negative cases in `test_non_v4_models_never_send_effort` (`:69-76`) are `deepseek-chat`, `deepseek-reasoner` and `deepseek-coder`, and none contains `flash`. The exact match is the right choice. Only add a negative such as `deepseek-flash-lite` if you want the exactness pinned.

### F3. Two docstrings in the test file still say "only deepseek-v4". Minor, taste.

- **Where:** `tests/ai/test_deepseek_reasoning_effort.py:7` ("and only for deepseek-v4 models") and `:73-74` ("Only deepseek-v4-* reasoning models honour reasoning_effort"). The production docstring was updated at `providers.py:145-147`. These two were not.
- **Cost:** a reader who trusts the docstring over the parametrize list gets it wrong. Nothing executes it.

## Questions answered

### Q1. Is the fix correct and minimal, and does anything else gate on the name?

**Correct and minimal: yes.** `providers.py:149` is `if not (model.startswith("deepseek-v4-") or model == "deepseek-flash"):`. The only caller is `DeepSeekProvider.generate` at `providers.py:471-473`, and it passes the model string unchanged. The fix adds one clause and changes nothing else.

**Other name gates in `src/`: none.** Measured with Grep:

- `model\.startswith|model ==|model !=|model in \(|in model\b|"flash" in|"pro" in|"v4" in|reasoner|model\.lower\(\)` over `src/`: the only hits are `providers.py:149` and two comparisons at `orchestrator.py:751` and `:799`. Those two compare against the configured `primary_model` for any name, so they are not a v4 gate.
- `\.model\s*(==|!=|in\b)|\.model\.startswith` over `src/`: no matches, so nothing branches on `response.model`.
- Pricing and cost tables (`PRICING|_PRICE_PER|cost_usd|usd_per|per_million|MODEL_COSTS|MODEL_PRICES`): no AI hits, so no per-model pricing exists.
- `deepseek-v4` literals in `src/` are config defaults (`config.py:183-246`, `:335-336`), an eval judge default (`eval.py:213`, `:271`), `PROVIDER_ALT_MODELS` and `CROSS_PROVIDER_FALLBACK` (`orchestrator.py:388`, `:394`), comments, and the OpenRouter default slug. None of them branches on the model.
- **Slug probe:** the only startup probe is the specialists' (`main.py:3474`, `specialists/runtime.py:226`). The brief model is never probed.
- **Token accounting and empty-content handling:** `DeepSeekProvider.generate` reads `usage.prompt_tokens`, `completion_tokens` and `total_tokens` for any model (`:499-508`). `_extract_chat_content` (`:62-91`) raises on empty content for any model and never reads `reasoning_content`. Measured over the replay's `results.json`: all 50 Flash calls returned all three usage keys and `served_model == "deepseek-flash"`, so `response.model` equals the configured primary. 47 finished with `stop` and 3 with `length`. The 3 cap hits were all in the guidance arm, which is not shipping.
- Outside scope but grepped: in `scripts/` and `frontend/src` the matches are comments, fixtures and a model list, and none filters on the name.

### Q2. Do the tests pin the behaviour at the seam, and would they catch a wrong fix?

Mostly yes. `test_body_sends_reasoning_effort_for_v41_flash` asserts the request body that `httpx` receives, which is the seam DeepSeek observes, and its failure message names the subject and the value it got. The mutants below were all applied to a copy of `12d05717`, run, and restored (`diff -q` confirmed the restore):

| Mutant at `providers.py` | Test file result | Verdict |
|---|---|---|
| M1: drop the `deepseek-flash` clause (the pre-fix code) | 2 failed, 25 passed | killed, which reproduces your M1 and the red commit |
| M2: widen to `startswith("deepseek-")` | 4 failed, 23 passed | killed, which reproduces your M2 |
| M3: `"flash" in model` | 27 passed (1705 passed across the AI suite) | survives, F2 |
| M4: alias `deepseek-flash` to `deepseek-v4-flash` in the body | 27 passed (1705 passed across the AI suite) | survives, F1 |
| M5: always return `"high"` for `deepseek-flash` | 1 failed, 26 passed | killed by `("none", "deepseek-flash")` at `:53`, so that row earns its place |

Red-first discipline holds: `301faa5a` touches only the test and the plan (`git show --stat`), and M1 is the pre-fix code, so the red state is in history. `ruff check --no-cache` over the two changed files printed `All checks passed!`, exit 0.

### Q3. Would anything in the brief chain fail at runtime with a `deepseek-flash` primary?

Nothing I could find would fail. One behavioural difference, measured by calling `_build_attempt_chain` on the `12d05717` code with a stub `ProviderManager` that has `deepseek` and `openrouter` registered, and two stand-in OpenRouter fallbacks (the real Nemotron slugs are in `.env.prod`, which I did not open):

- Pro primary: `pro x3, nemotron-a, nemotron-b, deepseek-v4-flash, deepseek-chat` (7 entries; Pro is deduplicated out of the alternates).
- Flash primary: `flash x3, nemotron-a, nemotron-b, deepseek-v4-pro, deepseek-v4-flash, deepseek-chat` (8 entries).

So after Flash is exhausted the chain reaches Pro, which matches the plan's premise row. The extra entry does not shrink earlier attempts: `_generate_text_with_fallback` (`orchestrator.py:786-798`) reserves only one minimum attempt's worth of time for what remains, whatever the length of the chain. The request parameters on every brief path (temperature 0.35, top_p 0.9, frequency_penalty 0.3, effort high at `orchestrator.py:908-926`) are the ones the replay sent 50 times without an error.

Not measured, labelled as such, and none of it is a defect in this diff:

- **Market, daily and weekly briefs run with `max_tokens` 8192** (`orchestrator.py:909`), and the replay measured only the narrative at 1024. If Flash at `high` ever returns empty content there, `_extract_chat_content` raises, the chain retries and falls back, and the fallback alert fires. That path is loud, not silent.
- **`deepseek-v4-flash` sits in the alternates, and the replay doc (item 4) says this key's `/models` does not list it.** If it 400s, one fallback entry is wasted. It was already in the Pro-primary chain, so this is not new.
- **Whether DeepSeek *honours* `reasoning_effort` on `deepseek-flash`, rather than merely accepting it, is not measured.** The replay had no no-effort arm. The fix's purpose is to make production send what the replay sent, and it does that.

## Suspicions that turned out fine

- **Exact `==` against a value from `.env.prod` with stray whitespace.** `startswith` would tolerate a trailing space and `==` would not. Checked: the contract's in-container check asserts `load_ai_config().brief_model` is exactly `deepseek-flash`, which catches whitespace before anyone reads the effort check.
- **Fallback entries inheriting effort.** `generate_with_provider` (`providers.py:785-786`) passes `high` to the OpenRouter Nemotron entries as `reasoning: {effort: high}`. That was already true with a Pro primary, so nothing changed.
- **Deploy ordering.** The `.env.prod` write fires on a recreate, and `deploy.ps1` builds the image from the tree before it recreates. So the key and the fix go live together, provided `12d05717` is in the build. An `up -d` recreate on the old image would run Flash without the effort, which is the silent drop this fix removes. This is an ordering note, not a code defect.
