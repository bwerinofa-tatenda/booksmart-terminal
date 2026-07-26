# Section 16 — Two-Stage AI Architecture

> **Scope:** This section covers the `AIOrchestrator` class — the coordination layer of the AI pipeline — including the two-stage signal generation flow, holiday-aware confidence adjustment, signal lifecycle management, and confirmation re-evaluation. The prompt and context layers are covered in Sections 17 and 18.

---

## 16.0 How Signal Generation Is Triggered — `signal_generation_loop` + `SignalLoopPolicy`

**Files:** `src/booksmart/main.py:960-1033`, `src/booksmart/signals/policy.py`, `src/booksmart/signals/repository.py`

Before walking through the two-stage AI pipeline itself, it helps to understand what *invokes* it. Signal generation is **not** event-driven from `KillzoneActivated`. Instead, an asyncio task — `signal_generation_loop()` — polls every 60 seconds and asks `SignalLoopPolicy.evaluate(current_killzone, now)` whether the current moment is eligible for a signal:

```python
while True:
    now = datetime.now(timezone.utc)
    current = killzones.get_current_killzone()
    decision = signal_loop_policy.evaluate(current, now)

    if not decision.should_generate:
        await asyncio.sleep(decision.sleep_seconds)
        continue

    signal = await orchestrator.generate_signal(active_instrument)
    if signal is None:
        # NO_SIGNAL — preserve slot, retry next cycle
        await asyncio.sleep(60)
        continue

    signal["killzone"] = decision.killzone_name
    signal["killzone_multiplier"] = decision.multiplier
    signal["killzone_signal_number"] = decision.slot_number
    signal_id = save_signal(signal)
    signal_loop_policy.record_signal(decision.killzone_name, now)
    await bot.broadcast_signal(signal)

    await asyncio.sleep(60)
```

`SignalLoopPolicy` is a tiny state machine (`signals/policy.py`). Its current implementation has minimal gating:

- **Outside any killzone** → `should_generate=False, reason="outside_killzone"`.
- **Inside a killzone** → `should_generate=True, reason="ready"`, with `killzone_name`, `multiplier`, and an incrementing `slot_number` (per killzone, per UTC date).

There is **no** warm-up delay, no cooldown between signals, no per-killzone cap, and no requirement that signals alternate direction. Same-direction signals are allowed. The slot counter (`record_signal`) tracks how many signals fired for a given killzone today; it is metadata, not a gate.

The policy resets all per-killzone state at the UTC date rollover (`_reset_if_new_day`).

**Important:** `orchestrator.generate_signal()` returning `None` is treated as **NO_SIGNAL** — the loop logs the result, does *not* call `record_signal`, and re-evaluates 60 seconds later. The slot is preserved.

**Design Decision:** A simple polling loop was chosen over event-driven dispatch because it makes the system reactive to mid-killzone state changes (e.g., the calendar declaring a holiday window in progress, a slot count change pushed via Telegram input, a configuration reload). An event-driven trigger fired on `KillzoneActivated` would only re-evaluate at killzone boundaries, missing those mid-window transitions. The cost is a 60-second polling tick of essentially no work; the gain is straightforward correctness.

**Warning:** Because the loop polls every 60s and `orchestrator.generate_signal()` itself can take 10–30s, the practical lower bound on signals-per-killzone is roughly one every 60–90 seconds. A killzone of 30 minutes therefore tolerates ~20 signal attempts in the worst case. The lack of a cooldown means consecutive `LONG` outputs from the AI will produce consecutive `LONG` Telegram broadcasts. If duplicate-suppression becomes a requirement, the place to add it is `SignalLoopPolicy` — not the orchestrator, which should remain stateless.

---

## 16.1 Design Rationale — Why Macro (Claude Opus) + Micro (DeepSeek) Are Separated

**File:** `src/booksmart/ai/orchestrator.py`

A single-model pipeline was the original design. It was replaced with the two-stage model after observing that a single model asked to simultaneously assess macro regime *and* generate a specific entry/stop/target consistently over-weighted whichever framing it anchored to first. The two tasks have different cognitive requirements:

| Stage | Task | Model | Why |
|---|---|---|---|
| Stage 1 (Macro) | Regime classification, positioning narrative, directional bias | Claude Opus | Best-in-class reasoning for synthesising multi-domain context (options, calendar, VPIN, delta) into a structured regime assessment |
| Stage 2 (Micro) | Microstructure confirmation, entry/stop/target | DeepSeek (`deepseek-chat`) | Fast, cost-effective, operationally focused; receives the macro brief as pre-digested context |

The macro output is a *text narrative*, not a structured response. It is passed verbatim into the micro prompt as the `## Upstream Macro Brief` section. This means the macro model's full reasoning is visible to the micro model, including caveats, regime uncertainty, and calendar context.

**Design Decision:** Claude Opus is used for macro because it handles very long context windows (100k+ tokens) without degrading on later content. The context document assembled by `ContextEngine` can exceed 5,000 tokens when all indicators, options data, and calendar are populated. A smaller model begins losing coherence in that range.

**Assumptions:** Both models must be available. If the macro model fails, `_run_macro()` catches the exception, logs a warning, and returns an empty string. The micro prompt then runs without the macro brief section — still viable but lower quality. If the micro model fails, `generate_signal()` returns `None` and the killzone fires without a signal.

---

## 16.2 Stage 1 (Macro): Regime Assessment and Directional Brief

**File:** `src/booksmart/ai/orchestrator.py` — `_run_macro()`

Stage 1 is straightforward: assemble context, build the macro prompt, call the provider.

```python
system, user = self.prompts.build_macro_prompt(ctx)
response = await self.providers.generate(
    system, user,
    preferred_provider=self._macro_provider,   # "claude" by default
    model=self._macro_model,                   # "claude-opus-4-6"
)
return response.text  # Plain text narrative
```

The response is a free-form narrative. There is intentionally no structured parsing of the macro response — the micro model is expected to extract the directional signal from the narrative text, which is more robust than fragile regex or JSON parsing of an unconstrained generation.

The macro brief is also stored on the signal dict (`signal["macro_brief"]`) so it can be displayed in the frontend signal card's "Expand Reasoning" panel and included in Telegram delivery.

---

## 16.3 Stage 2 (Micro): Microstructure Confirmation and Signal Generation

**File:** `src/booksmart/ai/orchestrator.py` — `generate_signal()`

Stage 2 builds the signal prompt with the macro brief injected, plus optional real-time UOA context from `UOASignalProvider.format_for_ai_context()`. The response is parsed by `_parse_signal_response()` into a structured signal dict.

```python
signal = self._parse_signal_response(response.text, ctx)
```

`_parse_signal_response()` uses keyword scanning rather than structured JSON output:

```python
if "LONG" in text_upper and "NO SIGNAL" not in text_upper:
    signal["signal_type"] = "LONG"
elif "SHORT" in text_upper and "NO SIGNAL" not in text_upper:
    signal["signal_type"] = "SHORT"
```

This is a deliberate pragmatic choice: forcing the model to emit structured JSON consistently requires careful prompt engineering and increases generation failures. A model that says "I see a LONG setup" produces a correctly parsed `LONG` signal. The raw response text is stored in `signal["raw_response"]` for human review.

**Warning:** The keyword scanning parser is vulnerable to ambiguous phrasing like "avoid going LONG here." This is a known limitation. The model's system prompt (from `skills/trader_expert.md`) explicitly instructs it to begin the response with the signal type or "NO SIGNAL" to reduce ambiguity. Do not remove or weaken that instruction.

---

## 16.4 Holiday Awareness — CLOSED (block), EARLY_CLOSE (0.7×), LOW_LIQUIDITY (0.8×) Confidence Adjustments

**File:** `src/booksmart/ai/orchestrator.py` — `generate_signal()`

Holiday context is read from `ctx["macro"]["holiday"]` which is populated by `ContextEngine._build_macro_context()`. Three holiday types are handled:

```python
if holiday and holiday.get("type") == "CLOSED":
    return None   # Block signal generation entirely

elif holiday_type == "EARLY_CLOSE":
    signal["holiday_adjustment"] = 0.7
elif holiday_type == "LOW_LIQUIDITY":
    signal["holiday_adjustment"] = 0.8
```

`CLOSED` markets produce a hard block — no API call is made to Stage 2, preventing unnecessary API spend and ensuring no signals fire when the instrument is not tradeable.

`EARLY_CLOSE` and `LOW_LIQUIDITY` do not suppress signal generation but attach a `holiday_adjustment` multiplier that the frontend displays as a confidence modifier. The AI is also informed of the holiday in the prompt (injected by `PromptBuilder._format_macro_section()`), so the model's confidence text often already reflects reduced conviction on its own.

**Assumptions:** The `EconomicCalendar` module must have loaded holiday data for the current date. If the calendar is unavailable or `get_holiday_today()` returns `None`, no adjustment is applied. This is the correct fail-open behaviour: assume normal trading conditions when holiday data is missing.

---

## 16.5 Signal Lifecycle — Generation → Confirmation Check → Invalidation

**File:** `src/booksmart/ai/orchestrator.py` — `_active_signals`, `check_confirmation()`

Signals transition through three states stored in `signal["status"]`:

| Status | Meaning | Trigger |
|---|---|---|
| `"ACTIVE"` | Signal is live; entry conditions still valid | Set on generation |
| `"INVALIDATED"` | Conditions have changed; do not enter | `check_confirmation()` returns `"INVALIDATED"` |
| `"INACTIVE"` | SL or TP hit (set by the frontend via `SignalUpdated`) | Downstream update |

`_active_signals` is an in-memory dict keyed by `signal_id` (auto-incrementing integer). Signals survive process restarts only if they are re-published by `main.py` on startup from a persistent store (currently not implemented — signals are ephemeral and lost on restart).

`check_confirmation()` re-evaluates an active signal using the *micro* model (Stage 2), since confirmation is a microstructure task, not a regime task:

```python
result["action"] = "CONFIRMED" if "CONFIRMED" in response.text.upper() else "INVALIDATED"
```

This same keyword-scanning approach applies — the confirmation prompt instructs the model to begin its response with `CONFIRMED` or `INVALIDATED`.

**Scalability:** `_active_signals` is unbounded — signals are added but never removed (only their status changes). For a typical session producing 5–10 signals, this is trivial. If the system runs for weeks without restart, the dict could grow large. A cleanup pass removing signals older than 24 hours is a reasonable future addition.
