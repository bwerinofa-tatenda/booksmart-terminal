# AI chat and trade procedures: Tower discovery leg 5, 2026-09-23

## STATUS

- **STATUS:** complete. Parts 1 and 2 are written, with findings F1 to F8. Resumed by a fresh
  agent (re-dispatch 2) at 13:08Z against base `cf56b9b4`; no file under `src/` changed between
  `028df6e5` and `cf56b9b4` (measured, `git diff --stat 028df6e5 cf56b9b4`), so the Part 1 anchors
  stand. HEAD moved to `c166e03c` during the leg, touching three task files and nothing under
  `src/` or `docs/` (measured, `git diff --stat cf56b9b4 HEAD`); line citations resolve against
  `cf56b9b4`.
- **LAST UPDATED:** 2026-09-23T13:37:38.7627930Z
- **DONE:**
  - Part 1 reads: `src/booksmart/ai/` (`providers.py`, `orchestrator.py`, `prompt_builder.py`,
    `narrative.py`, `narrative_validator.py`, `output_quality.py`, `eval.py`, `context_engine.py`,
    `specialists/runtime.py`), `config.py` (`AIConfig`), `main.py` (brief schedule and triggers),
    `websocket/server.py` (client actions), `telegram/bot.py` (handlers), `frontend/src` (grep),
    `signals/geometry.py`, `signals/construction.py`, `core/booksmart_data_models.py`, both
    narrative evaluation docs, `tasks/narrative-guidance-2026-09-23.md`, `docs/work-inventory.md`
    rows D595 to D598, the AI rulings and the Tower entry in `tasks/operator-rulings.md`,
    `docs/market-dynamics-ledger.md:7395-7427`, `tasks/intel-app-design-2026-09-01.md:143-145`.
  - Part 2 reads: `docs/trade-journal-review-2026-09-08.md` (whole), risk manual chapter 15
    (whole), trader manual 7.1, 7.5 to 7.8 and its labels, 9.9 to 9.11 and labels, 10.7 to 10.8
    and labels, chapter 11 (whole), 12.10 to 12.12.
  - Sections 0 to 7 written; section 8 partly written; section 10 drafted.
  - Re-dispatch 2, NEXT 1 done: rows 8 and 9 of section 1 settled (micro call and veto are
    fallbacks, skipped for a mech candidate). Row 1 corrected: the hourly entry point is
    `generate_bias_brief`, and `generate_market_brief` is dead code. Rows 3, 6 and 7 updated.
  - Re-dispatch 2, NEXT 2 done: F1 and F2 verified and written as finished, unapplied changes.
  - Re-dispatch 2, NEXT 3 done: read `chapters/archive-v1/07-checklists.md`,
    `chapters/08-worked-scenarios.md` (`:1-131`, `:476-590`), risk chapters 6, 13.5 and 14.7,
    both `practice.md` files, `sources/operator-trade-journal-extract.md`,
    `sprints/trade-management-sprint.md`, the CPC sources and `sources/cpc-assessment.md`, two
    findings and two preregistrations under `docs/trader-manual/findings/` (and the verdict lines
    of four more, by grep), risk claims RM-010, RM-027
    and RM-036, `tasks/operator-rulings.md:6575-6586`, the week-37 sizing calculator, rows D506
    and D536, and four memory files. Settled section 7's stop-floor row with a grep of `src/`.
  - Section 8 finished and grouped as 8.1 to 8.4; "The log" row mapped against
    `src/booksmart/journal/models.py`.
  - Section 9 written; F7 and F8 added to section 10.
  - Final pass: the manual's stop floors cited at 9.3 and the coin-flip bar at 9.4; F8 corrected,
    since equity can be derived from the balance deals; a cost-limit row added to section 7 from
    `deploy/Caddyfile`, `server.py` and the Tower session's answer (`c166e03c`).
- **NEXT:** none. The summary goes to the parent session.
- **OPEN:**
  - The live brief mode and `AI_MECH_CANDIDATE_ENABLED` rest on measurements from 2026-09-11 and
    2026-09-21 in other task files (section 1, row 1). This leg's brief grants no container probe,
    so neither was re-measured after the 2026-09-23 recreate.
  - No sub-agent or fork was dispatched by this leg.
  - For the operator: F7 (which sizing rule the desk uses), F8 (the practice-sheet sentence), and
    the tension in section 9 between the requested setup list and checklists and the manuals'
    deliberate rejection of both framings.

---

## 0. Scope, method and labels

This is research leg 5 of the Tower discovery (`tasks/tower-autodesk-2026-09-23.md:22-23`). It
answers two questions for the planned Discretionary desk: what the platform's LLM surfaces are
today and what a trade-idea second opinion would need, and what the manuals and task files already
define as setups, checklists, journaling and review.

Every claim carries a `file:line` and one label.

| Label | Meaning here |
|---|---|
| **mechanism** | Read from code or configuration. It says what the code does, not what happened. |
| **measured** | A count or timing that a command produced, either in this leg or in the cited document. |
| **observed** | Seen in a file or a grep result, where the claim is about what exists or what a document says. A grep zero is recorded as observed and never as proof of absence. |

Nothing here was run against the running containers. No `.env*` file was opened.

---

## 1. Every LLM surface today

| # | Surface | Entry point | Trigger | Model and provider | Output cap | Live now |
|---|---|---|---|---|---|---|
| 1 | Hourly market brief, mech mode | `generate_hourly_brief` calls `generate_bias_brief` (`main.py:4693-4697`, `:3996-4070`), which calls `generate_specialist_live_bias` (`orchestrator.py:2923`); that passes `mech_override` in `mech` and `mech_shadow` modes (`:3100-3116`), so `generate_brief_result` returns the code-built digest and directive (`:2242-2281`) | Cron hours `0-23` UTC (`main.py:30`, `:5036-5041`); session-open briefs at 22:00 and 23:00 UTC (`:5042-5047`) | None, except two LLM fallbacks inside the same cycle: a failed mech build falls back to the brain (`orchestrator.py:3098-3099`), and a directive repair re-prompts the brain without `mech_override` (`:3121-3129`); either one stamps the producer `llm` (`:332-334`) | n/a | Live. The code default is `mech` (`config.py:328`). `AI_BRIEF_MODE=mech` was measured in all three product containers on 2026-09-11 (`tasks/mech-calendar-step8-9-review-2026-09-11.md:191`), and `AI_MECH_CANDIDATE_ENABLED=true` on 2026-09-21 (`tasks/vp-code-map-2026-09-21.md:227`), which the config refuses outside `mech` or `mech_shadow` (`config.py:365-375`). Measured in those files; not re-probed after the 2026-09-23 recreate |
| 2 | Narrative over the mech brief | `orchestrator.py:2388-2450` `_narrate`; prompt `narrative.py:186-194`; validator `narrative_validator.py:30-46` | Each mech brief, only when `AI_NARRATIVE_ENABLED` is true | `AI_BRIEF_MODEL`, which D596 moved to `deepseek-flash` at `high` | 8192 tokens, 150 s timeout (`orchestrator.py:90`, `:92-93`) | OFF: `narrative_enabled` defaults to False (`config.py:332`, mechanism) and was False in all three containers at 09:07Z (`tasks/narrative-guidance-2026-09-23.md:151`, measured) |
| 3 | Market brief, brain LLM path | `generate_brief_result` without `mech_override`: `build_context` at `orchestrator.py:2283`, `build_brief_prompt` (`prompt_builder.py:463-559`), `_generate_brief_text_with_fallback` (`orchestrator.py:905-933`) | Row 1's schedule when `AI_BRIEF_MODE` is `llm` or `shadow` (`:3100-3109`); in `mech` mode only as row 1's two fallbacks; and row 6 in every mode | `AI_BRIEF_MODEL`; code default `deepseek-v4-pro` (`config.py:192-193`) | 8192 tokens, temperature 0.35, top_p 0.9, frequency penalty 0.3 (`orchestrator.py:905-933`) | Not the scheduled path in the measured config (mechanism) |
| 4 | Daily brief | `orchestrator.py:3367-3395` `generate_daily_brief_result`; prompt `prompt_builder.py:561-637` | Session reset, 21:00 or 22:00 UTC (`main.py:4628-4636`, `:4643-4644`) | Same brief chain as row 3 | Same as row 3 | Always LLM: not gated by `brief_mode` (mechanism) |
| 5 | Weekly brief | `orchestrator.py:3397-3416` `generate_weekly_brief_result`; prompt `prompt_builder.py:639-709` | Sunday 10:00 UTC plus a catch-up (`main.py:5029-5035`, `:5010-5027`) | Same brief chain as row 3 | Same as row 3 | Always LLM (mechanism) |
| 6 | On-demand brief over the WebSocket | `websocket/server.py:1316-1319` action `generate_brief`, handler `:1588-1638`, on the prod orchestrator (`main.py:3585`) | Authenticated WebSocket client message | Brain LLM path in every mode, because the handler passes no `mech_override` (`server.py:1595`; F1) | Same as row 3 | Reachable by any authenticated client, but no UI sends it: `frontend/src` names the action only in `MockDataSource.ts:46` and `:217-218` (observed, grep) |
| 7 | Manual file trigger | `manual_brief_trigger_loop` (`main.py:4123-4142`), file `runtime_triggers/brief_now.txt` (`:3587-3591`) | File appears; `MANUAL_BRIEF_TRIGGER_ENABLED` defaults to `1` | `generate_bias_brief` with label `MANUAL` (`:4133-4138`), so row 1's path | Same as row 1 | Enabled by default (mechanism) |
| 8 | Signal micro call | `orchestrator.py:1260` `generate_signal`; LLM call at `:1435-1447` | Signal slot, every `signal_interval_seconds` = 600 (`config.py:224`) | `micro` provider and model, default `deepseek-v4-pro` (`config.py:186-187`), fallback `qwen3.7-plus@alibaba` (`:198`), effort `none` (`:210`) | 6144 tokens (`orchestrator.py:1443`) | Fallback only. With `AI_MECH_CANDIDATE_ENABLED` true and a mech-produced directive the candidate is built in code and the call is skipped (`:1401`, `:1410-1424`); it runs when the directive's producer is `llm` (`:1402-1409`), which row 1's fallbacks cause. Every emitted signal from 2026-08-14 to 2026-09-07 was directive-shaped (`tasks/placement-path-parse-plan.md:47`, measured there) |
| 9 | Signal veto | `orchestrator.py:3495` `_veto_signal`; system prompt `_build_veto_system` at `:3446` | A LONG or SHORT candidate when `signal_veto_enabled` is True (`config.py:216`) and the candidate was not mech-produced (`orchestrator.py:1475`) | `veto` provider and model, default `deepseek-v4-pro` (`config.py:203-204`), effort `none` (`:211`) | 1024 tokens, temperature 0.10, top_p 0.85 | Fallback only, like row 8: retired for a mech candidate (`:1469-1475`) |
| 10 | Specialist panel | `ai/specialists/runtime.py:338` `generate_panel`, six specialists, `_invoke_one` at `:279-335` | Signal slot | `specialist_model` `deepseek-v4-flash` (`config.py:237`) | 4096 tokens, temperature 0.2 (`runtime.py:66`, `:70`) | OFF: `specialist_enabled` is False, "OFF by operator ruling 2026-07-30: signals must not require an LLM" (`config.py:239-242`, mechanism) |
| 11 | Signal confirmation | `orchestrator.py:3578-3618` `check_confirmation`; prompt `prompt_builder.py:711-733` | None | Micro chain | 4096 tokens, temperature 0.7 | Dead: no caller in any `.py` file, tests and scripts included (observed, grep) |
| 12 | Offline judge | `ai/eval.py:1-40` `BriefJudge`, `SignalJudge` | Manual script run | Configurable | n/a | Offline only: imported by `scripts/eval_macro_briefs.py`, `scripts/eval_signals.py` and tests (observed, grep) |
| 13 | Telegram inbound | `telegram/bot.py:126-130` handlers; `/signal_stats` at `:511-578` | Telegram messages | None | n/a | No handler calls an LLM (mechanism). The thread-input handlers at `:419-509` are unreachable, as `AGENTS.md` records |
| 14 | Chat or Q&A | None found | n/a | n/a | n/a | No chat action in `_handle_client_message` (`server.py:1303-1359`) or `_dispatch_history_action` (`:1460-1586`); no chat UI in `frontend/src` (observed, grep) |

`generate_market_brief` (`main.py:3941-3994`) is defined and never called: a grep for the name
over `src/booksmart` returns only its definition (observed). It calls `generate_brief_result`
without `mech_override`, so it would take the brain path. It is pre-existing dead code, recorded
here and not deleted. An earlier draft of row 1 named it as the hourly entry point; that was wrong,
and the row now names `generate_bias_brief`.

**What this means for the desk.** The platform has no conversational surface of any kind. Every
LLM call is single-turn: `BaseProvider.generate(system_prompt, user_prompt, ...)`
(`providers.py:175-191`) builds exactly one system and one user message, as the DeepSeek
implementation shows at `:462-470` (mechanism). A chat needs a message list that the provider
layer does not accept today.

---

## 2. Model and provider configuration

| Setting | Default in code | Where | Note |
|---|---|---|---|
| Brief provider and model | `deepseek` / `deepseek-v4-pro` | `config.py:192-193` | Production runs `deepseek-flash` (V4.1 Flash) at `high` since 08:24Z (D596, `docs/work-inventory.md:599`); measured in all three containers at 09:07Z (`tasks/narrative-guidance-2026-09-23.md:151`) |
| Brief effort | `high` | `config.py:209` | |
| Micro provider and model | `deepseek` / `deepseek-v4-pro` | `config.py:186-187` | Fallback `qwen3.7-plus@alibaba` (`:198`) |
| Veto provider and model | `deepseek` / `deepseek-v4-pro` | `config.py:203-204` | Effort `none` (`:211`) |
| Specialist model | `deepseek-v4-flash` | `config.py:237` | Runtime off (`:239-242`) |
| Brief mode | `mech` | `config.py:328` | Values `llm`, `shadow`, `mech_shadow`, `mech` |
| Narrative | False | `config.py:332` | |
| Environment prefix | `AI_` | `config.py:338` | |
| Provider fallback order | `DEFAULT_FALLBACK_ORDER` | `providers.py:733` | Used by `generate_with_provider` (`:761-810`) |
| DeepSeek HTTP timeout | 120 s | `providers.py:481` | |
| DeepSeek effort mapping | `_deepseek_reasoning_effort` | `providers.py:130-158` | Line `:149` accepts `deepseek-flash`, so the caveat in `docs/narrative-flash-replay-2026-09-23.md:106-108` is stale (observed) |
| Claude deep effort | needs `max_tokens >= 64000` | `providers.py:197-229` | |

**The brief fallback chain** (`orchestrator.py:760-903`, mechanism): after three attempts on the
primary model, it falls back to two Nemotron models on OpenRouter, then `deepseek-v4-pro`,
`deepseek-v4-flash` and `deepseek-chat` (D596, `docs/work-inventory.md:599`). A quality guard runs
on each reply (`:836-842`), a fallback raises an alert (`:866-871`), and an exhausted chain raises
`RuntimeError` (`:892-903`).

| Budget constant | Value | Where |
|---|---|---|
| Slot budget | 0.8 of the interval, 480 s at 600 s | `orchestrator.py:63-66` |
| Minimum attempt | 15 s | `:71` |
| Veto reserve | 120 s, at most 0.25 of the budget | `:76`, `:81` |
| Per-attempt cap | 150 s | `:86` |
| Narrative timeout | 150 s | `:90` |
| Narrative `max_tokens` | 8192 | `:92-93` |

---

## 3. Context assembly

| Piece | Where | What it does | Label |
|---|---|---|---|
| `ContextEngine.build_context(instrument)` | `context_engine.py:118-263` | Builds one dict for one product at `now = datetime.now(timezone.utc)` (`:125`). There is no `as_of` time and no price argument | mechanism |
| Heatmap keys | `:150-158` | Key levels, targets, dynamics, regime, removed levels | mechanism |
| Level and block keys | `:169-208` | `absorption_at_levels`, COB blocks, ranked targets, far stacks | mechanism |
| Reaction, options, hedging | `:228-238` | `level_reaction`, options, hedging pressure, 0DTE | mechanism |
| Calendar | `:243-244` | A 4-hour window. A TODO at `:241-242` says this "may be too short for session planning. Consider separate windows for immediate signal risk, same-day risk, and weekly briefs" | mechanism, observed |
| Freshness | `:261` | `_freshness_meta` | mechanism |
| `get_summary` | `indicators/liquidity/dynamics.py:851` | The one definition. `get_dynamics_summary` returns it (`indicators/liquidity/heatmap.py:526-527`), `get_heatmap_summary` puts it under `dynamics` (`:702-710`), and it lands in the context as `heatmap_dynamics` (`context_engine.py:154`); the other hits in `src/` are comments (`websocket/serializers.py:799`, `signals/bias_tracker.py:669`) and a config comment (`indicators/liquidity/config.py:76`) | observed, grep |
| Prompt sections | `prompt_builder.py:1018-1903` `_format_context_sections` | Renders delta `:1121`, SVI `:1163`, absorption `:1181`, sweeps `:1197`, large trades `:1314`, heatmap `:1457`, liquidity targets `:1505`, COB blocks `:1527`, liquidity markers `:1616`, volume profile `:1732`, absorption at levels `:1772`, options `:1808`, hedging pressure `:1844`, calendar `:1896`, level reaction `:1956` | mechanism |
| Distance to levels | `prompt_builder.py:2094-2226` `_format_decision_relevance` | Measures `distance_ticks` from the current price only | mechanism |
| Current price | `prompt_builder.py:1962-1973` | Read from the context | mechanism |
| Audience frame | `prompt_builder.py:2011` | "trader reading on Telegram, must act in next 30-60 min" | mechanism |
| Facts-only position block | `prompt_builder.py:2295-2338` `_format_active_position` | Renders an open position as facts. The same pattern would carry a user's trade idea | mechanism |
| Skills files | `prompt_builder.py:326-353` `_load_skill` | Raises on a missing or empty file; the GC `trader_expert` prompt is 83,461 characters | mechanism |
| Narrative table | `narrative.py:128-183` | `bound_values` drops None (`:128-144`); `_side` gives above, below or at against the current price only (`:147-155`); `_table` drops `NONE` and folds levels that share a value (`:158-183`) | mechanism |

---

## 4. Cost and latency: what is recorded

| Item | Recorded? | Where | Label |
|---|---|---|---|
| Tokens and latency per call | In memory only | `AIResponse` carries `prompt_tokens`, `completion_tokens`, `total_tokens`, `cached_tokens`, `latency_ms`, and has no cost field (`providers.py:161-172`) | mechanism |
| OpenRouter cost | Requested, not kept | Usage accounting "cost + cached" requested at `providers.py:562-564`; no field stores it | mechanism |
| Brief result | In memory | `BriefGenerationResult` carries tokens and latency (`orchestrator.py:311-329`) | mechanism |
| Stored briefs | No model, token or latency column | `market_briefs` has `id`, `instrument`, `content`, `session`, `generated_at`, `is_weekly`, `brief_type` (`core/booksmart_data_models.py:344-359`) | mechanism |
| Brief metrics | None found | Grep for a metric recording brief tokens or latency returned nothing | observed, grep |
| Brief failures | Provider and chain length | `brief_failures` (`booksmart_data_models.py:362-385`) | mechanism |
| Signal attempts | Latency | `signal_attempts.latency_ms` (`:120`), `staging_signal_attempts` (`:168`) | mechanism |
| Specialist findings | Latency, provider, model | `staging_specialist_findings` (`:221`) | mechanism |
| Veto tokens | Logged, not stored | `orchestrator.py:3553`, `:3561` | mechanism |

**Measured numbers that exist, all for the narrative call:**

| Run | Completion tokens | Latency | Where | Label |
|---|---|---|---|---|
| Flash, prompt before 2026-09-23 | median 489 | median 3.2 s | `docs/narrative-flash-replay-2026-09-23.md:51-54` | measured |
| Rev 3 prompt against the prompt before it, concurrent | median 1,014 against 552; p90 1,670; max 3,944 against 907 | median 4.9 s against 3.1 s; max 16.8 s against 5.1 s | `tasks/narrative-guidance-2026-09-23.md:73-80` | measured |
| D598 | Token cost about doubles | | `docs/work-inventory.md:597` | observed |

No measured cost in money exists for any surface, and no measured latency exists for the daily,
weekly or on-demand briefs (observed, section 4 rows above).

---

## 5. Failure classes

| # | Failure | Where it was seen | Size | Label | State |
|---|---|---|---|---|---|
| 1 | Invented target or anchor | Narrative, V4-Pro | 5 of 13 directional accepts (`docs/narrative-brief-evaluation-2026-09-20.md:112-119`) | measured | Narrative off |
| 2 | Wall role invented | Narrative, Flash | 6 of 25 before guidance, 0 of 22 with it (`docs/narrative-flash-replay-2026-09-23.md:51-54`) | observed (hand-graded) | Guidance deployed 09:50Z (D598) |
| 3 | Level on the wrong side of price | Narrative, Flash | 7 of 25 before, 2 of 22 with a sentence, about 16 against 0 with side given as data (`tasks/narrative-guidance-2026-09-23.md:73-80`, `:104-106`) | observed (hand-graded) | Side now supplied as data |
| 4 | Validator false rejection | Narrative | 278 of 279 `numeral` rejections were the D586 bug (`docs/narrative-brief-evaluation-2026-09-20.md:50-68`) | measured | Fixed by D586 |
| 5 | Garbled prose | Narrative | 9 of 63 accepts (`:136-140`) | observed | Open |
| 6 | Rules leaking into prose | Narrative, Flash with guidance | 9 of 22 (`docs/narrative-flash-replay-2026-09-23.md:87-94`) | measured | Reduced in rev 3 |
| 7 | Out of tokens | Narrative | 3 of 25 at a 1024 cap (`:87-94`); cap now 8192 (`orchestrator.py:92-93`) | measured | Fixed by D598 |
| 8 | Narrative cannot disagree with the directive | Narrative | By construction (`docs/narrative-brief-evaluation-2026-09-20.md:159-161`) | mechanism | Design property |
| 9 | Provider failure | Narrative | 13 of 307 attempts (`:41-46`) | measured | |
| 10 | Unguarded numbers | Daily and weekly briefs | `daily_brief_schema_issue` checks fields, regime and range consistency and never compares a number with the facts supplied (`output_quality.py:213-255`); `brief_output_quality_issue` says of itself "This is not a writing-quality judge" (`:258-320`) | mechanism | Open |
| 11 | Missing skill file | Every prompt | Once cut the GC system prompt from 83,461 characters to 628; now raises (`prompt_builder.py:326-353`) | mechanism | Fixed |
| 12 | Interpretation | All | "Interpretation is not enforceable at all, ever" (`narrative_validator.py:3-4`) | mechanism | Design limit |

The narrative guard is the only numeric guard: the model writes `[[placeholder]]` tokens and code
binds the values (`narrative.py:186-222`); the validator checks `directive_delimiter`, `numeral`,
`unknown_placeholder`, `regime_mismatch` and `lean_contradicts_bias` (`narrative_validator.py:30-46`).
It has no role check, which is recommendation 3 of the 2026-09-20 evaluation and was excluded from
D598 on purpose (`tasks/narrative-guidance-2026-09-23.md:37-40`).

---

## 6. Operator rulings on AI in the loop

| Date | Ruling | Where |
|---|---|---|
| 2026-07-30 | Specialists off: "signals must not require an LLM" | `config.py:239-242` |
| 2026-09-02 | Intel app shape S1 | `tasks/operator-rulings.md:3895-3896` |
| 2026-09-02 | The dormant LLM runtime stays; narrative on demand is deferred | `:3901-3902` |
| 2026-09-02 | Performance definitions to be locked | `:3909-3914` |
| 2026-09-07 | "where the AI comes in is stringing together the facts into prose, it doesnt invent numbers or facts, just interprets" | `:4733-4734` |
| 2026-09-07 | The brief splits into a mech half and a narrator half; the signal stays mech | `:4738-4753` |
| 2026-09-14 | Week 37 risk rules: "rule 2 decides whether to take a trade and rule 1 sizes it" | `:6583-6584` |
| 2026-09-14 | Narrative ordered on | `:6755-6774` |
| 2026-09-21 | "something missing ... when im discretionary": a candlestick reading over 30 m, 1 h, 4 h and daily | `:7114-7123` |
| 2026-09-21 | "as much as the specialists are now mech they are capable of being done by AI i want that capability to be availbable" | `:7240-7242` |
| 2026-09-22 | "this actually seems useful ... switch it off for now" | `:7412-7413` |
| 2026-09-22 | Revisit the narrative "only when the signal itself has an edge"; "better prose around a directive with no edge makes a wrong call more persuasive rather than more useful" | `:7572-7573`, `:7584-7586` |
| 2026-09-23 | Walls get prompt guidance; "we do need to lower that rejection rate" | `:7979-8000` |
| 2026-09-23 | The target is net expectancy | `:8002-8019` |
| 2026-09-23 | Narrative is additive; the flag is the operator's call; switch to Flash | `:8024-8078` |
| 2026-09-23 | Tower gets two desks; the Discretionary desk has AI chat (item 5); "no defined edges, no trade procedures, no pre-trade checklist and no trade-validation checklist" (item 6); planning ends the work | `:8110-8141`, items `:8126-8129`, `:8139` |

**Two tensions the design has to face, both observed from the rulings above.** First, the
2026-09-22 ruling ties the narrative to the signal having an edge, and D597 found no bracket edge
that survives the holdout (`docs/work-inventory.md:598`); a chat that argues a trade idea is prose
around a call with no measured edge, which is the case that ruling warns about. Second, the
2026-09-07 ruling limits the AI to interpretation of supplied facts; a free chat is the surface
where that limit is hardest to enforce, since the placeholder pattern binds numbers only when the
model is told which numbers exist.

The 2026-09-01 intel design says narrative on demand "needs a backend with model credentials. That
is an S2-shaped addition" (`tasks/intel-app-design-2026-09-01.md:143-145`). That premise is weak:
the booksmart backend already holds the model credentials and the WebSocket server already starts
an LLM call on a client message (`server.py:1588-1634`, mechanism). A chat RPC is therefore an
S1-shaped read-side addition in booksmart, like `generate_brief`.

---

## 7. What a trade-idea second opinion needs

The request asks for a second opinion on entry, stop and target, and on context and positioning,
with the AI reading platform data.

| Need | What exists | Gap | Label |
|---|---|---|---|
| Multi-turn conversation | Single-turn `generate` (`providers.py:175-191`) | A message-list call on the provider layer | mechanism |
| A client action to ask | `generate_brief` action and the REPLY envelope (`server.py:1316-1319`, `:1444-1448`) | A request/reply chat action with a `reqId`; `generate_brief` sends no reply today | mechanism |
| A chat UI | None (`frontend/src`, observed) | New panel in Tower | observed |
| State at the idea's price and time | `build_context` is live-only (`context_engine.py:118-125`) | A state read that takes the user's entry, stop and target; and for a review of a past idea, an `as_of` time | mechanism |
| Levels near the entry, stop and target | The level catalogue `_build_catalogue` (`signals/construction.py:932-1023`) and `structural_levels` (`:1529-1550`) over a live context; `_nearest_for_display` (`prompt_builder.py:1384`); `_side` against the current price only (`narrative.py:147-155`) | A function that lists catalogue levels between and around the three user prices, with side and distance in ticks and in stops | mechanism, observed |
| A mechanical plan to compare against | `plan_trade_geometry(*, direction, entry, tier, params, structural_levels=(), recipe_stops=(), atr_points=None)` is pure over any entry (`signals/geometry.py:462-486`); only caller `orchestrator.py:3926` | Call it with the user's entry and show where its stop and targets differ from the user's | mechanism |
| Normal movement for the stop | Two floors, and they differ. In code, `plan_trade_geometry` drops any stop closer than 0.5 ATR (`signals/geometry.py:43-46`, `:498-519`, D324), and the signal carries `stop_floor_ticks` (`orchestrator.py:3973-3974`). That floor fails open when ATR is missing (`geometry.py:498-500`), which the first weekly review found on 8 lagged signals, "leaving 18-tick stops on gold" (`docs/work-inventory.md:536`, D506). In the manual, per-product stop floors from normal movement, measured (9.3, `docs/trader-manual/chapters/09-getting-in-managing-getting-out.md:82-89`; label at `:605-609`), which are not in code: a grep of `src/booksmart` for `stop_floor\|min_stop\|noise_floor\|floor_ticks` finds only the ATR floor | A check that places the user's stop against both floors, and that says so when ATR is missing instead of passing | mechanism, measured, observed |
| Base rates for the setup | No edge: D595 (`docs/work-inventory.md:600`) and D597 (`:598`). Time-of-day availability: "the clock is a filter and never a signal" (`docs/market-dynamics-ledger.md:7395`), usable window 12:00 to 15:00Z (`:7404`). Random-entry baseline in trader manual 9.4 (`docs/trader-manual/chapters/09-getting-in-managing-getting-out.md:219`, `:257-258`), applied as step 4 of 9.11 (`:584-590`) | No per-setup base rate exists, because no setup list exists (section 9) | measured, observed |
| A guard against invented numbers | Narrative placeholder binding and validator (section 5) | Extend to a chat reply: every number in the reply must be a bound fact or the user's own number; add the role check the validator lacks | mechanism |
| A fact block for the user's idea | `_format_active_position` pattern (`prompt_builder.py:2295-2338`) | A sibling block for a proposed trade | mechanism |
| A confirmation analogue | `check_confirmation` (`orchestrator.py:3578-3618`), dead and fragile (F3, F4) | Do not reuse as is | mechanism, observed |
| The week or day ahead | Weekly prompt asks for "Key levels and scenarios to watch next week" (`prompt_builder.py:705`); daily prompt says "never guess or invent a level" (`:574-576`) | The calendar context is 4 hours (`context_engine.py:243-244`); no guard on numbers (failure 10) | mechanism |
| A record of each exchange | None | A table for questions, bound facts, model, tokens and latency; `market_briefs` lacks those columns | mechanism |
| A cost limit | Caddy proxies `/ws/gc*`, `/ws/es*` and `/ws/nq*` to each product's WebSocket server (`deploy/Caddyfile:75-82`), so the actions sit on the public edge behind the passphrase login. The server's only rate limiter guards that login (`server.py:366`, `:1410-1431`); `_handle_generate_brief` has no in-flight or count guard (`:1588-1640`); tokens are held in memory only and OpenRouter's cost is requested and not kept (section 4) | A per-request and per-day cost cap before a chat action ships. The Tower session makes the same point and leaves the provider, the data a request may send and the cap to the operator (`tasks/tower-autodesk-2026-09-23/from-tower-session.md:108-110`, committed after the base in `c166e03c`) | mechanism, observed |
| A link to the trader's own trades | `journal_positions` exists (`docs/trade-journal-review-2026-09-08.md:294-306`) | Join an idea to the position it became | observed |

---

## 8. Procedures in the manuals and task files

Grouped by what each item would feed: a setup list (8.1), a pre-trade checklist (8.2), a validation
checklist (8.3), and the trade and the review after it (8.4). "Labels in the source" quotes the
source's own evidence label. "Used anywhere?" says whether a tool, page or table applies the item.
A path that does not start with `docs/`, `tasks/` or `src/` is under `docs/trader-manual/`, a bare
chapter file name is in `docs/trader-manual/chapters/`, `from-signal-diagnosis-session.md` is in this
directory, and a bare `:line` refers to the file last named in that row or, failing that, in the
nearest row above.

### 8.1 What a setup list would be built from

| Item | Where | What it is | Labels in the source | Used anywhere? |
|---|---|---|---|---|
| Eleven scenario cards | Trader manual chapter 8 (`chapters/08-worked-scenarios.md`): four families (`:47-62`); each card gives State, Side, Context, Where, What confirms, What kills it and When not to take it (`:105-131`) | Aids for recognising a situation already reached through chapter 7: "not a list of setups to hunt for" and "never as a menu" (`:18-22`). The "what kills it" line is the most important line on a card (`:507-510`), and a section's conditions void more trades than a card's (`:518-521`) | Only scenario 8's timing figures and the normal-movement thresholds are measured (`:488-489`). Every pattern, side, confirmation and invalidation is practitioner convention, and "this manual has not tested whether any of them wins money" (`:491-495`); no target in the manual is measured (`:20-22`) | Not in any tool (observed) |
| The bar a card must clear | Chapter 8, `:525-590` | A card has to beat a coin flip on the same product, day and side (`:554-556`). The 42% figure was the long side only, and a random short wins 55 to 58% (`:525-529`); with each week's direction removed, a random gold long wins 46.9% (`:535-538`); ES and NQ can't be checked yet (`:538-541`). The measurement it asks for is a split by the state each scenario requires, and it leaves the decision to chapters 9 and 10 (`:583-590`) | measured (the baselines); not measured and it matters (every card) | No |
| Setup-shaped ideas already tested | `findings/value-area-fade-2026-08-05.md`, `findings/marker-and-exit-studies-2026-08-04.md`; summarised in chapter 8 at `:561-579` | Fading a departure from the prior value area; a large 10-minute imbalance; the absorption and sweep fade against a matched baseline | Fade: "null at every horizon" (`value-area-fade-2026-08-05.md:213`), +5 with a range of -4 to +14 at every horizon from 30 m to 3 h (`08-worked-scenarios.md:561-565`). Imbalance: no better at any threshold (`:566-568`). Absorption and sweeps: "NULL, and the study cannot be rescued by more analysis" (`marker-and-exit-studies-2026-08-04.md:11`), the matched sample having collapsed to 16 absorption events on ES against 347 on GC (`:30-37`). Also null: `findings/directional-results-symmetric-2026-08-05.md:57`, `findings/overnight-continuation-2026-08-04.md:7` ("Answer: no"), `findings/thrust-trailing-threshold-2026-08-08.md:56`. Pending: `findings/within-session-and-event-timing-STUDY-PENDING.md:4` | measured | No |
| The operator's setup catalogue | `sources/operator-trade-journal-extract.md:217-265` | Eight examples from 13 written days, 13 Oct to 14 Nov 2025 (`:3-5`): confluence stack, drop-base-rally out of value, three rejections, large longs at the extreme (declined), HVN liquidity grab, Asian entry, Asian reversal, the New York open playbook; and one stop moved out of fear | OPERATOR provenance: "Strong evidence about process. No evidence at all about profitability." (`:7-8`); "It cannot measure anything" (`:48`) | Proposed as "Eight setups in section 5" of the manual (`:440`); chapter 8 is organised by state instead (observed) |
| The operator's confirmation, targets, stops and exits | Same file | Confirmation is two closed 5-minute bars in direction inside a window (`:179-186`), momentum or absorption bars (`:188-197`), and a large long at the extreme is a trap (`:203-205`); timing is a preference, not a gate (`:207-211`). Targets are resting liquidity clusters, which give a price and no time (`:285-303`). Four stop rules (`:309-315`); 2% per position, 1% after a 5% total loss (`:322-323`); time exits (`:327-344`) | As above | The target doctrine went into the manual plan (`:441`); none of it is in a tool (observed) |
| CPC sources | `sources/cpc/`: the three indexes are link lists (`00-context-index.md:1-9`, `10-positioning-index.md:1-11`, `20-confirmation-index.md:1-13`); timing is "the most important pillar" (`21-confirmation-timing.md:3`); gold large volume is 1000+ and big volume 500+ on a 5 m candle (`24-confirmation-mom-large-vol.md:5-7`). Assessed in `sources/cpc-assessment.md` | The operator's earlier method notes. The "Best" page reads "Momentum + Large Volume + Delta" (`cpc-assessment.md:58`) | "No claim in these sources has been evidence-classified yet" (`:5`); positioning and confirmation are "in substance, unwritten" (`:34`); the timing table conflicts with the killzones, and neither may enter the manual as fact (`:107-141`); "CPC modernization is an interview, not an edit" (`:147`) | Demoted from the manual's spine to one chapter (`:56`) |
| Trigger ideas and their screen status | The operator's list (`tasks/operator-rulings.md:8121-8125`); status in `from-signal-diagnosis-session.md:22-31` | Panel states, breakout and large trades failed their holdouts; the value area fade is not screenable yet; UOA alerts, absorption events, loading, sweeps and reactions are untested | measured by that session | A screen result, not a setup list |

### 8.2 What a pre-trade checklist would be built from

| Item | Where | What it is | Labels in the source | Used anywhere? |
|---|---|---|---|---|
| Archive checklist, v1 | `chapters/archive-v1/07-checklists.md` | The most complete checklist structure in the repo: pre-session A1 to A12 (`:23-52`), a timing gate B1 to B6 (`:61-78`), a geometry gate B7 to B10 (`:80-95`), pre-entry C1 to C10 (`:99-135`), stand aside D1 to D8 (`:139-150`), in the trade E1 to E8 (`:154-172`), after the session F1 to F6 (`:176-199`), and dated platform checks G (`:203-232`). C1 reads "Which card is this? Name it. If you cannot, you do not have a setup." (`:103`) | Superseded and headed "DO NOT TRADE FROM THIS FILE": its timing windows, killzones and dead-time verdict were overturned (`:1-8`). A3 to A5 are "prompts to look, not gates" (`:44-48`); C5 is "Judgement, not a rule" (`:107`); the geometry gate is "a reason to skip a trade, never a reason to take one" (`:93-95`), and "The system does not enforce it... sub-1R signals emit normally" (`:89-91`) | No |
| Context, positioning, confirmation (CPC) | Trader manual 7.1 (`chapters/07-building-a-trade-idea.md:29-45`) | Three questions in a fixed order; "A confirmation without context and positioning is not a signal" | "This whole chapter is method, not evidence" (`:458-460`); from one trader's practice (`:467-468`) | Not in any tool (observed) |
| Idea statement | 7.6 (`:334-351`) | "Because [context], I expect price to [do what] at [where], and I will act when [confirmation]. I am wrong if [what]." | Method | Not in any tool |
| Two lists: liked and disliked | 7.6 (`:353-397`) | Written before acting; a gate, never a size input: "An objection you cannot answer is a reason not to take the trade" (`:368-369`) | From one trader's records; the manual changed it from a sizing input to a gate on purpose (`:483-489`) | The operator's own practice, where it set the size: a live objection meant half size or no trade (`sources/operator-trade-journal-extract.md:66-73`). Not in any tool (observed) |
| What changed in the last hour | 7.7 (`:408-412`) | Say what changed before acting | From one trader's records (`:470-474`) | No |
| Sitting out, in writing | 7.8 (`:444-452`) | A no-trade day needs a written reason | From one trader's records | No |
| The test before you enter | Trader manual 9.11 (`chapters/09-getting-in-managing-getting-out.md:575-599`) | Eight questions: invalidation beyond normal movement, target named as structure, target in stops and breakeven rate, the random-entry bar (gold long 46.9%, short 53.1%), contracts, one or two parts, time limit, what else is held | The stop floors and baseline are measured on the project's data (`:605-621`); the time exit is convention, and the 3-hour limit is "not even convention" (`:642-647`) | No |
| Supplied numbers are information | 9.10 (`:558-571`), 10.7 (`chapters/10-risk-and-survival.md:326-344`), 11.3 (`chapters/11-working-with-machine-information.md:68-95`) | A supplied stop may be a default; "A check that always passes is not a check" | Observed about machine output (`11-working-with-machine-information.md:136-138`) | No |
| Four questions before the order | Trader manual 10.8 (`chapters/10-risk-and-survival.md:348-366`) | Invalidation beyond normal movement, loss as the current fraction, open-risk cap, can you see the market | Convention (`:387-389`) | No |
| How to weigh written machine commentary | 11.3 (`11-working-with-machine-information.md:86-90`) | "read the reasoning and not the conclusion"; prose is more persuasive than a number without being better evidence | Convention and reasoning (`:140-142`) | Bears directly on an AI chat |
| Session routine | 11.5 (`:119-130`) | Before: area, obvious prices, options, hour type, then the context sentence before any signal. After: which CPC step was wrong | Convention (`:140-142`) | No |
| Desk protocol: before the session | Risk manual 15.2 (`docs/risk-manual/chapters/15-the-desk-protocol.md:50-68`) | Six checks: equity, daily limit, distance to the floor, noise floor per product, reset time and calendar; monthly re-measure of the noise floor | "Reasoned, carrying no numbers of its own" (`:213-214`) | No |
| Desk protocol: before each trade | 15.3 (`:72-102`) | Six account questions (trade number, other position, headroom, three sizes, stop outside the noise floor, time to the reset), then size by the smallest of three | Borrowed figures from chapters 4, 6, 7, 9 (`:216-220`) | No |
| Six pre-commitments | Risk manual 13.5 (`docs/risk-manual/chapters/13-emotional-risk.md:141-154`) | At most three trades a day; close one before opening another; never move a stop against yourself; work out the size before the order and round down; stop at the count; one sentence for each rule broken | "Not measured, and it is the whole chapter: whether any of this changes behaviour. No data in this project describes a trader." (`:203-206`) | No |
| Operational checklist | Risk manual 14.7 (`docs/risk-manual/chapters/14-operational-risk.md:227-237`) | Seven steps: the reset time, reset before the trade, a resting stop, close before the reset and the weekend, the last trading day, reconcile equity, name movements that were not trades | Not measured: overnight and weekend excursion, "the largest hole" (`:265-268`), and costs (`:274-275`) | No |
| Sizing rule in the manual | Risk manual chapter 6 (`docs/risk-manual/chapters/06-the-size-of-one-position.md:75-86`); claim RM-036 (`docs/risk-manual/claims-register.md:799-811`) | The day's first position risks two fifths of the daily loss limit, each later one 70% of the headroom left today, and none more than a fifth of the distance to the floor; three trades a day; "Work out all three, take the smallest" (`:86`) | ASSERTED by the operator over arithmetic on 2026-08-08, replacing RM-027, which he judged "far too small to reach a target" (`claims-register.md:380-381`, `:799-811`). Exceedances measured on about 215 ES, 751 GC and 219 NQ losing trades (`06-the-size-of-one-position.md:620-623`); "Not measured, and it matters: the win rate and the payoff" (`:629-630`) | No tool applies it: every `headroom` hit in `src/booksmart` is a time, token, memory or disk budget, and every hit in `frontend/src` is in the heatmap code (observed, grep) |
| Sizing rule on the week-37 desk | `tasks/signal-week-37-artifact-2026-09-14.md:134`, `:170`, and its calculator code at `:752-753`; the published page is `tasks/signal-week-37/index.html` | R = min(headroom / 30, equity / 500), which is 0.200%, applied after rule 2, a stop smaller than the slot's median move: "rule 2 decides whether to take a trade and rule 1 sizes it" (`tasks/operator-rulings.md:6575-6586`) | Cites `claims-register.md:392-396`, the RM-027 claim that `:380` marks superseded by RM-036 (observed). See F7 | The only sizing calculator found (observed, grep for the formula over `tasks/`, `src/booksmart` and `frontend/src`) |
| Journal recommendations | `docs/trade-journal-review-2026-09-08.md:264-290` | Settle the drawdown rule; trade 0.01 lots until an edge is measured; "No entry without a written pre-trade line: direction, entry, stop, target, and the reason" (`:274-277`); one trade per direction per session (`:278-279`); stop guidance from median adverse excursion 6.3, p75 10.1 (`:280-283`); 15 of 18 entries fell outside the COMEX cash session (`:284-286`) | Recommendations over measured findings | Not adopted in any tool (observed) |

### 8.3 What a validation checklist would be built from

| Item | Where | What it is | Labels in the source | Used anywhere? |
|---|---|---|---|---|
| The measurement design | `from-signal-diagnosis-session.md:43-54` | Seven rules: freeze each setup's definition, side and geometry before any outcome; score on `minute_bars` from the emission minute, count a minute touching both stop and target as a loss, and report R after a 2-tick cost; beat random minutes within 60 minutes either side and plain momentum at the same geometry; cluster the SE by session and require 30 trades over 5 sessions; discover, hold out, then confirm on future sessions only; correct across setups and looks, with no pass mark "until a pre-registered look"; split the history at every deploy that changes a setup's inputs | The session's judgement over its measured rounds; its scorer `scripts/score_state_expectancy.py` "already does most of it" (`:43-44`) | Round two and the frozen confirmation round (`:8-15`); never applied to a discretionary setup |
| What the data can detect | `from-signal-diagnosis-session.md:35-41` | Holdout SE of 0.065 to 0.186 R per candidate over 6 to 8 sessions; a pass is a coin flip at a true edge of 0.15 to 0.40 R at 16 sessions and 0.10 to 0.26 R at 32; sessions, not trades, set the error | measured and mechanism, as labelled there | The power a validation record would state before its first look |
| The coin-flip bar | Chapter 8 (`chapters/08-worked-scenarios.md:554-556`); the random-entry baseline in 9.4 (`chapters/09-getting-in-managing-getting-out.md:219`, `:257-258`), applied as step 4 of 9.11 (`:584-590`) | Same product, same day, same side | measured (the baselines) | No |
| Preregistrations | `findings/prereg-fade-long-2h.md`, `findings/prereg-gold-thrust-p95.md`, both filed 2026-08-08 | One primary criterion and the null conditions fixed in advance (`prereg-fade-long-2h.md:70-93`); ES, GC and NQ pooled, with sessions from 2026-08-05 held out (`:46-48`) | A +10 effect needs 155 product-days, so the earliest run is about 2027-05, and gold alone would take 17 months (`:104-117`); under the fixed `c_spread` construction the sample already shows -6.7 (`:27-37`). The gold thrust "cannot answer its own question before 2028. The effect it rests on already halved" (`prereg-gold-thrust-p95.md:9-10`) | No run result found (observed; a grep for the two file names matched only `claims-register.md` and one finding) |
| Trade-management sprint | `sprints/trade-management-sprint.md` | Opened 2026-08-04 for what happens after entry and how wide the stop has to be (`:3-5`): four pillars (`:22-110`) and one dataset read four ways (`:114-142`), designed against the trap "that killed the placement grid: 180 cells searched, 1 survivor, 2.81 expected by chance" (`:116-117`) | Its status line reads "not started. Blocked on the Docker engine (500s)" (`:7`); whether any of its measurements ran later was not checked. It uses v1 section numbers (`PLAN-v3.md:207`) | No |
| The confirmation round | `tasks/edge-confirmation-2026-09-23.md`, frozen at `d31bbc98` (`from-signal-diagnosis-session.md:12-15`) | The 15 fixed panel candidates, scored only on sessions from 2026-09-24, with verdicts at 16 and 32 sessions against a Bonferroni bar over 15 × 2 | A frozen plan; its build waits on the Go quota, and nothing is running (`:15`) | The weekly review carries it from 2026-10-03 (memory `weekly-signal-review.md`, observed) |

### 8.4 In the trade and after it

| Item | Where | What it is | Labels in the source | Used anywhere? |
|---|---|---|---|---|
| What to write down | Trader manual 12.10 (`chapters/12-trading-psychology.md:417-440`) | Four lines per trade (context written first, invalidation, outcome box, anything off-plan) and one line per session; review weekly | Convention; the run arithmetic is measured (`:487-506`) | No |
| Desk protocol: during the trade | Risk manual 15.4 (`docs/risk-manual/chapters/15-the-desk-protocol.md:106-124`) | Four rules: never move the stop against you, no cut at a quarter, may cut past half to nine tenths, hold past nine tenths | From chapter 9's bands (`:219-220`) | No |
| Desk protocol: after the session | 15.5 (`:128-136`) | Closing equity, movements that were not trades, rule breaks, fill in the log | Reasoned | No |
| The log | Risk manual 15.6 (`docs/risk-manual/chapters/15-the-desk-protocol.md:140-184`) | Per-trade fields (12) and per-day fields (5), with "worst point, in units of risk" as the field that matters | "Not measured: whether keeping this log improves anything" (`:227-230`) | Partly, by the MT5 journal (D536). Of the 12 per-trade fields, `journal_positions` gives four directly (time opened, time closed, product and direction, size) and a fifth by counting (trade number today); equity at entry is derivable from the balance deals that `journal_deals` keeps (`src/booksmart/journal/models.py:41`). The other six (distance to the floor, money at risk, stop distance, result and worst point in units of risk, rule broken) need the stop price, which neither table stores (`models.py:49-137`), the account's floor, or a written sentence (mechanism). The worst point also needs a `minute_bars` join, done once by hand, in points (`docs/trade-journal-review-2026-09-08.md:143-169`) |
| Weekly review | Risk manual 15.7 (`docs/risk-manual/chapters/15-the-desk-protocol.md:188-207`) | Five items: fourth trades, size against the rule, worst-point rate, rule-break sentences, distance to the floor | Reasoned | No |
| Trade journal review | `docs/trade-journal-review-2026-09-08.md` | 18 GC trades on an evaluation account: net -889.11, win rate 4 of 18, profit factor 0.432 (`:94-108`); no edge, MFE 12.09 against MAE 12.32 (`:143-169`); 7 of 14 losses over the R budget (`:185-198`); the platform said MECH_WAIT 67 times and was not in the loop (`:228-254`) | Mostly measured; the drawdown rule is "not measured and it matters" (`:120-127`) | One-off review |
| Practice sheet, trader manual | `docs/trader-manual/practice.md` | Five markers (`:55-91`); a session row and a trade row (`:102-126`); a seven-step weekly review (`:246-266`); progression gates over 10 and 40 sessions (`:270-340`). It leaves out "Which scenario from chapter 8 it was", because such a column "rewards finding them" (`:141-143`), and anything the platform showed (`:145-148`) | The whole sheet is rulings, and whether it improves reading is not measured (`:372-403`). Marker 5 stage 3 is blocked: it needs "entry, exit, excursion and the read that preceded each one, over hundreds of trades" (`:362-363`), and waits until "trade records exist as data rather than as handwriting" (`:365-366`) | By hand: "Nothing in this project records your trades" (`:46-48`), which D536 has made partly untrue (F8) |
| Practice sheet, risk manual | `docs/risk-manual/practice.md` | Runs inside chapter 15 (`:51-55`): five markers (`:69-104`), a 13-column trade log that adds the clause you called and the clause that bound (`:108-131`), an eight-question weekly review (`:318-349`) and the two questions that are the whole review (`:351-368`). It leaves out win rate, money, the setup and feelings (`:140-167`) | Rulings; not measured | By hand (`:57-61`), with its own trigger: "worth revisiting when trade records land, because half of what follows would then fill itself in" (`:58-59`). See F8 |
| MT5 trade journal | D536 (`docs/work-inventory.md:564`); `src/booksmart/journal/`, `scripts/ingest_journal.py` | An EA export ingested into `booksmart_data.journal_deals` and `journal_positions` (`docs/trade-journal-review-2026-09-08.md:303-306`): 37 deals and 18 positions on 2026-09-08, idempotent on re-run | The zone `Europe/Athens` is measured twice, by a basis fit against `GCZ6` bars and by a fresh export reading `gmt_offset_seconds=10800`. The broker's DST calendar is not measured, with a removal trigger to confirm it before 2026-10-25, and `JOURNAL_SERVER_TIMEZONE` is not persisted but handed to the operator as one `.env.prod` line (all `docs/work-inventory.md:564`) | Ingested by hand with `docker exec` (`docs/trade-journal-review-2026-09-08.md:296-301`). The EA's clock froze while MT5 was closed (`docs/work-inventory.md:564`), so an export needs the terminal running |
| Weekly signal review | D506 (`docs/work-inventory.md:536`); spec `tasks/signal-review-2026-09-05.md` | Every weekend, each platform signal since the last signal-and-brief deploy is scored on the exchange minute bars rather than the live record; the first run found T1 first on 23 of 45, T3 first on 14 and the stop first on 22 | measured | Weekly. It reviews the platform's signals, not the trader's trades; from 2026-10-03 it carries the confirmation round's looks (memory `weekly-signal-review.md`, observed) |

---

## 9. What is missing

The operator named the gap as "no defined edges, no trade procedures, no pre-trade checklist and no
trade-validation checklist" (`tasks/operator-rulings.md:8128-8129`), and the brief adds a post-trade
review loop. Each has material in the repo (section 8). None exists as a procedure that is defined,
tested and applied by a tool.

| Gap | Would be built from | What is missing | Label |
|---|---|---|---|
| A defined setup list | The eleven cards and their fields (8.1); the operator's eight examples and his confirmation rule; the operator's trigger list and its screen status (`from-signal-diagnosis-session.md:22-31`) | Definitions frozen as data (condition, side, geometry) before any outcome is seen, as the measurement design requires (`from-signal-diagnosis-session.md:46`). Trigger inputs stored with each signal: `raw` is null on the `cumulative_delta` rows (`:101-102`). And a setup that has cleared a screen, of which there is none: D595 found no panel state that calls the side, D597 passed 0 of 15 at the holdout (`:8-11`), and every setup-shaped idea the manual project tested was null (8.1) | measured (the screens); observed (no list) |
| A pre-trade checklist | Archive v1 sections A to D as the skeleton; the current items in 7.6, 7.7, 9.11, 10.8 and risk 15.2, 15.3, 13.5 and 14.7; one sizing rule; the journal review's "No entry without a written pre-trade line" (`docs/trade-journal-review-2026-09-08.md:274-277`) | One current list: the items are spread over eight chapters of two manuals (trader 7, 9, 10 and 11; risk 6, 13, 14 and 15), and the only consolidated list is superseded (`chapters/archive-v1/07-checklists.md:1-8`). A record: nothing stores a pre-trade line, so the check cannot be audited afterwards. One sizing rule (F7). And evidence: every item is convention or reasoning, and whether any of it changes behaviour is not measured (`docs/risk-manual/chapters/13-emotional-risk.md:203-206`) | observed; convention |
| A validation checklist | The measurement design and what the data can detect (8.3); the coin-flip bar; the preregistration format; the placement-grid warning | A per-setup validation record: the frozen definition, the look schedule with its power, the result at each look, and a Perf view that shows interim numbers with no pass mark until a pre-registered look (`from-signal-diagnosis-session.md:52-53`). Today the design runs only as a scorer and a frozen plan for the 15 panel candidates. Nothing validates a discretionary setup, and the two manual preregistrations can't report before about 2027-05 and 2028 | mechanism; measured (the power) |
| A post-trade review loop | 12.10, 15.4 to 15.7, both practice sheets, the MT5 journal (D536), the journal review, and D506 as the pattern for a scored weekly review | The link from the read to the position. The journal gives fills, times, prices and the close reason; the stop, the context sentence, the clause called and the clause that bound, the invalidation and the rule-break sentence are in no table (8.4, "The log"). The worst point needs a `minute_bars` join that exists only as a hand query. No review is generated: D506 reviews the platform's signals, and the trader's weekly review is kept by hand. Marker 5 stage 3 stays blocked, since it needs the read over hundreds of trades against the 18 on record (`docs/trader-manual/practice.md:362-363`) | observed; measured (18 positions) |

**One record would close three of the four.** A pre-trade record written in Tower (side, entry,
stop, target, the context sentence, the two lists, the clause called) is the checklist's audit
trail. It is also the read that marker 5 and the review loop lack, and, joined to
`journal_positions` by product and time, it supplies the stop that turns the journal's fills into
results and worst points in units of risk. The trader gives the same fields when asking the AI chat
for a second opinion (section 7), so the chat is a natural place to write that record. This is a
design option for the parent session, not a ruling.

**A tension the operator has to settle.** The operator names the missing setup list and checklists
as the problem (`tasks/operator-rulings.md:8128-8129`). The manuals and the operator's own recorded
practice reject both framings on purpose:

- The cards are "not a list of setups to hunt for" and are to be used "never as a menu"
  (`chapters/08-worked-scenarios.md:18-22`).
- The practice sheet leaves out "Which scenario from chapter 8 it was", because such a column
  "rewards finding them" (`docs/trader-manual/practice.md:141-143`).
- "The operator does not run a checklist" (`sources/operator-trade-journal-extract.md:66`), and the
  extract proposed that "The two-sided ledger replaces any checklist framing" (`:438`).
- The ledger set the operator's size (`:72-73`), where chapter 7.6 made it a gate on purpose
  (`chapters/07-building-a-trade-idea.md:483-489`).

One reconciliation: a setup is a definition to screen and measure rather than a menu to hunt from,
and the checklist records the two lists and the account checks rather than ticking confluences.
That changes doctrine and manual text, so the choice goes back to the operator.

---

## 10. Findings finished but unapplied

This leg may edit only this report, so each finding is written as a finished change for the
operator or the parent session to apply.

| # | Finding | Status |
|---|---|---|
| F1 | **Verified (mechanism).** The WebSocket `generate_brief` handler calls `generate_brief_result(self._instrument)` with no `mech_override` (`server.py:1595`), on the prod orchestrator (`main.py:3585`), so it runs the brain LLM path in every brief mode; the docstring says only the two specialist cycle methods pass the override (`orchestrator.py:2235-2238`). Its effects in mech mode: an LLM-written brief, with no number guard (failure 10), is saved to `market_briefs` (`server.py:1625`), sent to every WebSocket client (`:1634`) and broadcast to the product's Telegram briefs topic (`:1637-1638`); and because `cache` defaults to True it also resets the bias tracker (`orchestrator.py:2365-2371`) that the live signal slot reads (`:2176-2190`), without installing a new snapshot as the hourly brief does (`:687-690`). No UI sends the action (row 6), so today it fires only from a hand-crafted authenticated message. **Finished change, unapplied:** inject the brief trigger instead of the orchestrator, so `set_brief_deps` takes the `generate_bias_brief` closure and the handler awaits it with `source_label="ON_DEMAND"`, the same route the manual file trigger takes (`main.py:4133-4138`). **Pin:** a server test wiring a recording trigger and an orchestrator whose `generate_brief_result` raises; sending `generate_brief` must run the trigger once with `ON_DEMAND` and publish no brain brief. Whether the action should exist at all in Tower is a design call | Verified; unapplied because this leg edits only its report |
| F2 | **Verified (mechanism).** `MockDataSource.ts:217-218` answers `generate_brief` with `{briefId, status: 'queued'}`, but the server returns before its reply code for this action (`server.py:1316-1319`), so a real client's RPC would reject after the 15 s `REQUEST_TIMEOUT_MS` (`frontend/src/services/ws/rpc.ts:9`, `:71-74`) while the brief still generates and broadcasts. No caller exists in `frontend/src` (observed, grep), so it is latent. **Finished change, unapplied:** when `reqId` is present, reply at once through `_send_reply` with `{status: 'queued'}` and run the generation as a task, because the brief chain can outlast 15 s many times over (150 s per attempt, `orchestrator.py:86`); the brief then reaches the client as the `MarketBriefEvent` the handler already publishes (`server.py:1627-1634`). The mock's `briefId` cannot be known before `save_brief` (`:1625`), so the mock drops it. A Tower chat reply can also outlast 15 s (the slowest measured narrative call took 16.8 s, section 4), so a chat action needs the same queued-then-event shape or a longer timeout from the start | Latent; unapplied for the same reason |
| F3 | `check_confirmation` reads any reply containing "CONFIRMED" as confirmed, so "NOT CONFIRMED" confirms (`orchestrator.py:3608`) | Latent: the method has no caller (observed). Pre-existing dead code, so it is reported and not deleted |
| F4 | `build_confirmation_prompt` passes only `signal_type`, `entry_price` and `timestamp` (`prompt_builder.py:719-720`) yet tells the model to "Reference the original invalidation conditions and check each one" (`:730`) | Latent, same dead path |
| F5 | Daily and weekly LLM briefs have no guard against invented numbers (`output_quality.py:213-255`) | Gap against the 2026-09-07 ruling; a design decision, not a bug fix |
| F6 | Brief model, tokens and latency are never persisted (`booksmart_data_models.py:344-359`) | Gap; needed before any chat cost can be measured |
| F7 | **Observed.** Two sizing rules are in use. The risk manual carries RM-036 (`docs/risk-manual/chapters/06-the-size-of-one-position.md:75-86`, `docs/risk-manual/claims-register.md:799-811`), which the operator set on 2026-08-08 because he judged 0.200% "far too small to reach a target" (`claims-register.md:380-381`). The week-37 desk applies RM-027's formula, R = min(headroom / 30, equity / 500) (`tasks/signal-week-37-artifact-2026-09-14.md:134`, `:752-753`), and cites `claims-register.md:392-396`, the claim that `:380` marks superseded. It does so on a recommendation of mine that the operator went with on 2026-09-14, and my question offered only that formula as rule 1 (`tasks/operator-rulings.md:6575-6579`), so the superseded rule entered the desk through my framing, not through a ruling on RM-036. This leg's brief names the same formula (`briefs.md:185`), and the memory file `risk-manual-sizing-rule.md` still gives 0.200% as the rule. A pre-trade checklist or a Tower size field needs one rule. **Decision for the operator:** which rule the desk sizes by; the other document then points to it | Unapplied: a doctrine choice, and the memory file is not this leg's to edit |
| F8 | **Observed.** Both practice sheets say "Nothing in this project records your trades" (`docs/trader-manual/practice.md:46-48`, `docs/risk-manual/practice.md:57-61`). Since 2026-09-08 the MT5 journal records fills: 37 deals and 18 positions (D536, `docs/work-inventory.md:564`). The risk sheet names this as its own trigger, "worth revisiting when trade records land" (`docs/risk-manual/practice.md:58-59`), and so does the memory file `manual-practice-programs-await-trade-records.md`. The trigger has half fired: open and close times, product, side, size, prices, profit and the close reason are data now (`src/booksmart/journal/models.py:113-135`), and equity can be derived from the balance deals; the stop, the clauses, the read and the rule-break sentence are not (8.4, "The log"). **What the replacement sentence must carry:** which columns the journal now fills and which stay by hand. The manual contract forbids referring to anything findable only in the code (`AGENTS.md`, "What the manual writing contract still requires") | Unapplied: manual prose is the operator's |
