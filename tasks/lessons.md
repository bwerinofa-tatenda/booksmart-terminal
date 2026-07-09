# Lessons learned

Corrections from the operator + patterns to never repeat. Read at session start.

---

## 2026-06-27 — Test pipelines end-to-end, not just providers in isolation

**Trigger:** Operator asked "did you also test if the providers are wired properly by sending test prompts to all of them, for all pipelines." I had only run a provider-level smoke test (each provider answers a "hello" prompt). That missed a deterministic production bug.

**The miss:** A provider returning 200-OK on a toy prompt does NOT prove the model can produce a pipeline's actual output contract. The veto pipeline (deepseek-v4-pro + reasoning_effort=none) returned empty content deterministically — but only when exercised with a real veto prompt through the real provider path.

**Rule:** When wiring or changing model routing, add a **pipeline-level** test that sends a realistic contract-shaped prompt to each pipeline's configured primary and confirms the response is **parseable** by the production parser — not just HTTP-200. Provider-level tests are necessary but insufficient. Keep `scripts/test_pipeline_routing.py` as the template.

---

## 2026-06-27 — DeepSeek-direct rejects reasoning_effort=none; reasoning models eat max_tokens

**Fact (verified against api.deepseek.com):** DeepSeek's `reasoning_effort` accepts ONLY `high|low|medium|max|xhigh`. Sending `none` returns **HTTP 400** ("unknown variant `none`"). The internal unified vocabulary (`none`/`off`/`disabled` = "disable reasoning") is an OpenRouter-ism — DeepSeek has no disable variant, so the only way to get the model default is to **omit the field**.

**Second fact:** deepseek-v4-pro is a reasoning model whose internal thinking **consumes tokens from max_tokens**. With a small max_tokens (e.g. 512 for a veto), reasoning can exhaust the entire budget → `finish_reason=length`, empty content. The budget must leave headroom for reasoning + answer.

**Fix applied:** `_deepseek_reasoning_effort` (providers.py) maps the internal vocab: `none`/empty/None → omit; valid levels → pass through; only fires for `deepseek-v4-*` models. Pinned by `tests/ai/test_deepseek_reasoning_effort.py`.

**Rule:** Provider reasoning-effort translation is provider-specific. OpenRouter's `{"enabled":false}` ≠ DeepSeek's omit ≠ Anthropic's absence. Never reuse one provider's vocabulary for another without verifying against the real API.

---

## 2026-06-27 — Trace EVERY consumer of a helper before changing its contract

**Trigger:** The empty-content fix (raise in `_extract_chat_content` on `content=""`) was correct for the generation path but broke the **specialist startup probe**, which is FATAL in live mode (`python -m booksmart` refuses to start). The probe used `max_tokens=4`; reasoning models spend that on thinking and emit nothing → my new raise → probe returns False → boot crash. Verified 5/5 deterministic.

**The miss:** I changed shared parsing logic and verified the *generation* paths but not every *consumer*. The probe (`specialists/runtime.py:probe_model`) goes through the same provider call but with a tiny token budget incompatible with reasoning models — a path I didn't trace.

**Rule:** When changing a shared helper's failure contract (e.g. now-raises-on-empty), grep for EVERY call site and trace each one, not just the obvious ones. "Tests pass" is necessary but not sufficient — the probe's stub-provider test passed because stubs don't hit the real empty-response behavior. The regression only surfaced against a live reasoning model. Fix applied: probe `max_tokens` 4 → 256.
---

## 2026-06-29 - Degenerate text is broader than exact repetition

**Trigger:** Operator reported the regenerated weekly brief was still nonsense even after the `XNUM` / repeated-token guard passed. The output had high token diversity but was still unusable: missing market levels such as `Point of Control ()`, then a long synonym-chain word salad.

**The miss:** I treated "degenerate" mostly as placeholder loops, repeated tokens, low diversity, and exact n-grams. Bad model output can evade those checks by producing high-diversity filler that has little market vocabulary and repeats loose semantic patterns rather than exact phrases.

**Rule:** For production brief acceptance, combine repetition checks with domain-shape checks: reject empty market placeholders, long outputs with weak market-term density, and excessive generic filler runs. Always run the guard against the exact operator-provided bad artifact before calling it fixed.
