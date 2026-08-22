# Section 18 — Prompt Builder

> **Scope:** This section covers `PromptBuilder` — the component that transforms the raw context dict into formatted prompts for each AI task. It covers the four prompt types, the skills system, structured response parsing, and the UOA context injection pattern.

---

## 18.1 Prompt Taxonomy — Macro Brief, Signal, Confirmation, Brief

**File:** `src/booksmart/ai/prompt_builder.py`

`PromptBuilder` has five public `build_*` methods, each corresponding to a specific AI task:

| Method | Called By | Model | Purpose |
|---|---|---|---|
| `build_macro_prompt()` | `AIOrchestrator._run_macro()` | Claude Opus | Regime assessment + directional bias for Stage 1 |
| `build_signal_prompt()` | `AIOrchestrator.generate_signal()` | DeepSeek | Microstructure signal generation for Stage 2 |
| `build_confirmation_prompt()` | `AIOrchestrator.check_confirmation()` | DeepSeek | Re-evaluate active signal conditions |
| `build_brief_prompt()` | `AIOrchestrator.generate_brief()` | Claude Opus | Human-readable market brief for Telegram |
| `build_weekly_brief_prompt()` | `AIOrchestrator.generate_weekly_brief()` | Claude Opus | Weekly recap from daily brief history |

All methods return `tuple[str, str]` — `(system_prompt, user_prompt)` — to match the `BaseProvider.generate()` interface which accepts separate system and user messages.

---

## 18.2 System vs. User Prompt Structure

Each prompt has a fixed system prompt sourced from a *skills file* and a dynamic user prompt assembled from the context dict.

### Skills Files

Skills files live in `skills/` at the project root:

| File | Used By | Content |
|---|---|---|
| `skills/market_macro.md` | `build_macro_prompt()`, `build_brief_prompt()`, `build_weekly_brief_prompt()` | System instructions for macro analysis: regime classification framework, how to interpret GEX regimes, calendar context, UOA interpretation |
| `skills/trader_expert.md` | `build_signal_prompt()`, `build_confirmation_prompt()` | System instructions for signal generation: entry/stop/target format, confirmation criteria, invalidation conditions |
| `skills/options_flow.md` | `build_signal_prompt()` (UOA section only) | Guidance for interpreting options flow in the context of a trade signal |

Skills files are loaded lazily and cached in `_skills_cache`:

```python
def _load_skill(self, name: str) -> str:
    if name in self._skills_cache:
        return self._skills_cache[name]

    rel = self._skills_paths.get(name)
    path = (_REPO_ROOT / rel) if rel else (SKILLS_DIR / f"{name}.md")
    if not path.exists():
        raise FileNotFoundError(
            f"skills file for {name!r} not found at {path} "
            f"(template ai.skills path: {rel!r})"
        )
    content = self._substitute_skill_tokens(path.read_text(encoding="utf-8"))
    if not content.strip():
        raise FileNotFoundError(f"skills file for {name!r} at {path} is empty")
    self._skills_cache[name] = content
    return content
```

A missing or empty skills file raises `FileNotFoundError`. There is no fallback: an
empty prompt must never ship. Until 2026-08-11 this returned `""` and the persona
sites substituted a short hard-coded prompt, which on GC cut the signal system
prompt from 83,461 characters to 628 while still emitting, so a mis-pathed
`ai.skills` entry reached the live signal path as quietly weaker output. Those
defaults are deleted.

Note the path resolution above: the skill is resolved from the product's template
(`ai.skills.macro` / `.trader` / `.options`, repo-root-relative), not from a
top-level file named after the skill. The three prompt skills are forked per
product under `skills/{es,gc,nq}/`.

**Warning:** The skills files are the primary tuning mechanism for model behaviour. Editing `trader_expert.md` is the first action to take when signal quality degrades. The skills files are read at runtime, not at startup — changes take effect on the next prompt call without restarting the process.

---

## 18.3 UOA Context Injection into Signal Prompts

**File:** `src/booksmart/ai/prompt_builder.py` — `build_signal_prompt()`

Real-time UOA context is injected as a distinct section in the signal prompt:

```python
if uoa_context:
    flow_skill = self._load_skill("options_flow")
    interpretation = self._extract_uoa_interpretation(flow_skill)
    uoa_section = f"""## Real-Time Options Flow (UOA)
{uoa_context}

{interpretation}
---
"""
```

The `options_flow` skill provides the model with guidance on *how to interpret* the UOA data — e.g. that a large call block at a strike above current price suggests institutional upside positioning, whereas a put sweep below current price may signal hedging rather than directional bets. This interpretation guidance is extracted from the skill file and appended immediately after the UOA data.

The signal prompt instructs the model:

> *UOA aligned with signal direction → increase confidence. UOA opposed → reduce confidence or pass. HIGH/EXTREME UOA events warrant explicit mention.*

**Assumptions:** `uoa_context` is a pre-formatted string from `UOASignalProvider.format_for_ai_context()`. If no UOA events are present or the signal provider is not configured, `uoa_context` is an empty string and the UOA section is omitted entirely. The model is not told that UOA is absent — it simply does not have that section.

---

## 18.4 Structured Response Parsing (`_parse_signal_response`)

**File:** `src/booksmart/ai/orchestrator.py` — `_parse_signal_response()`

The signal response parser uses keyword scanning rather than structured JSON:

```python
text_upper = text.upper()

if "LONG" in text_upper and "NO SIGNAL" not in text_upper:
    signal["signal_type"] = "LONG"
elif "SHORT" in text_upper and "NO SIGNAL" not in text_upper:
    signal["signal_type"] = "SHORT"

if "HIGH" in text_upper:
    signal["confidence"] = "HIGH"
elif "MEDIUM" in text_upper:
    signal["confidence"] = "MEDIUM"
```

Entry price, stop loss, and targets are not extracted by the parser — they remain `None` / `[]` in the signal dict. Instead, `signal["bias_reasoning"]` stores the full response text, which the frontend renders as the signal reasoning narrative. Price levels mentioned in the text are readable by the trader but not parsed into typed fields.

**Design Decision:** A structured JSON output schema was prototyped but abandoned due to model instability: DeepSeek occasionally emitted malformed JSON (missing braces, trailing commas) under long-context conditions, causing parse failures mid-session. The keyword parser never fails — if neither "LONG" nor "SHORT" is found, the signal type defaults to `"NO_SIGNAL"` and the response is still stored for audit.

**Scalability:** The parser is O(n) in the length of the response text. At typical response lengths (300–800 tokens ≈ 2,000–5,000 chars), this is negligible. No concern here.
