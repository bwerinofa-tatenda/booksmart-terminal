# AI chat and trade procedures: Tower discovery leg 5, 2026-09-23

## STATUS

- **STATUS:** in progress. Part 1 (LLM surfaces) is written from finished research. Part 2
  (procedures) is partly written.
- **LAST UPDATED:** 2026-09-23T10:36:23.4787547Z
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
- **NEXT:**
  1. Verify two Part 1 liveness questions and update section 1 rows 8 and 9: does the signal
     micro LLM call run under the mech signal path, and does `_veto_signal` run in mech mode?
     Grep the callers of `_veto_signal` and `_micro_provider` in `src/booksmart/ai/orchestrator.py`.
  2. Verify findings F1 and F2 in section 10 before calling them bugs: read
     `orchestrator.py:2215-2290` (what `mech_override` does) and the frontend call site of
     `generate_brief` (does the real client wait for a reply?).
  3. Part 2 reads still to do: `docs/trader-manual/chapters/archive-v1/07-checklists.md`,
     `docs/trader-manual/chapters/08-worked-scenarios.md` (`:1-86` and `:476-600`),
     `docs/risk-manual/chapters/14-operational-risk.md:227-241`,
     `docs/risk-manual/chapters/13-emotional-risk.md:141-176`,
     `docs/risk-manual/chapters/06-the-size-of-one-position.md` (the sizing rule), both
     `practice.md` files, `docs/trader-manual/sources/operator-trade-journal-extract.md`,
     `docs/trader-manual/sprints/trade-management-sprint.md`, the CPC source index, rows D536 and
     D506 in `docs/work-inventory.md`, and four memory files (practice programs, sizing rule, MT5
     pipeline, weekly signal review).
  4. Finish section 8, write section 9, then return a summary of at most 400 words.
- **OPEN:**
  - The live value of `AI_BRIEF_MODE` in the three containers was not probed in this leg; the
    code default is `mech` (`config.py:328`).
  - No sub-agent or fork was dispatched by this leg.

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
| 1 | Hourly market brief, mech mode | `main.py:3941-3962` `generate_market_brief`, then `orchestrator.py:2215-2376` `generate_brief_result`; the mech path is `:2242-2281` | Cron hours `0-23` UTC (`main.py:30`, `:5036-5041`); session-open briefs at 22:00 and 23:00 UTC (`:5042-5047`) | None. The mech directive digest is built in code | n/a | Default mode is `mech` (`config.py:328`, mechanism) |
| 2 | Narrative over the mech brief | `orchestrator.py:2388-2450` `_narrate`; prompt `narrative.py:186-194`; validator `narrative_validator.py:30-46` | Each mech brief, only when `AI_NARRATIVE_ENABLED` is true | `AI_BRIEF_MODEL`, which D596 moved to `deepseek-flash` at `high` | 8192 tokens, 150 s timeout (`orchestrator.py:90`, `:92-93`) | OFF: `narrative_enabled` defaults to False (`config.py:332`, mechanism) and was False in all three containers at 09:07Z (`tasks/narrative-guidance-2026-09-23.md:151`, measured) |
| 3 | Market brief, LLM mode | `orchestrator.py:2283-2371`: `build_context` at `:2283`, `prompt_builder.py:463-559`, `_generate_brief_text_with_fallback` at `:905-933` | Same schedule as row 1 when `AI_BRIEF_MODE` is `llm` or `shadow` | `AI_BRIEF_MODEL`; code default `deepseek-v4-pro` (`config.py:192-193`) | 8192 tokens, temperature 0.35, top_p 0.9, frequency penalty 0.3 (`orchestrator.py:905-933`) | Not the default mode (mechanism) |
| 4 | Daily brief | `orchestrator.py:3367-3395` `generate_daily_brief_result`; prompt `prompt_builder.py:561-637` | Session reset, 21:00 or 22:00 UTC (`main.py:4628-4636`, `:4643-4644`) | Same brief chain as row 3 | Same as row 3 | Always LLM: not gated by `brief_mode` (mechanism) |
| 5 | Weekly brief | `orchestrator.py:3397-3416` `generate_weekly_brief_result`; prompt `prompt_builder.py:639-709` | Sunday 10:00 UTC plus a catch-up (`main.py:5029-5035`, `:5010-5027`) | Same brief chain as row 3 | Same as row 3 | Always LLM (mechanism) |
| 6 | On-demand brief from the dashboard | `websocket/server.py:1316-1319` action `generate_brief`, handler `:1588-1634` | Authenticated WebSocket client message | Brief chain, LLM brain path (see F1 in section 10) | Same as row 3 | Reachable whenever the server runs (mechanism) |
| 7 | Manual file trigger | `main.py:3587-3599`, file `runtime_triggers/brief_now.txt` | File appears; `MANUAL_BRIEF_TRIGGER_ENABLED` defaults to `1` | Follows the market-brief path | Same as rows 1 to 3 | Enabled by default (mechanism) |
| 8 | Signal micro call | `orchestrator.py:1260` `generate_signal`; LLM call at `:1443` | Signal slot, every `signal_interval_seconds` = 600 (`config.py:224`) | `micro` provider and model, default `deepseek-v4-pro` (`config.py:186-187`), fallback `qwen3.7-plus@alibaba` (`:198`), effort `none` (`:210`) | 6144 tokens (`orchestrator.py:1443`) | To verify (NEXT 1): signals have been mechanical since the ruling of 2026-07-30 (`config.py:239-242`) |
| 9 | Signal veto | `orchestrator.py:3446-3576` `_veto_signal` | Each candidate signal when `signal_veto_enabled` is True (`config.py:216`) | `veto` provider and model, default `deepseek-v4-pro` (`config.py:203-204`), effort `none` (`:211`) | 1024 tokens, temperature 0.10, top_p 0.85 | To verify (NEXT 1) |
| 10 | Specialist panel | `ai/specialists/runtime.py:338` `generate_panel`, six specialists, `_invoke_one` at `:279-335` | Signal slot | `specialist_model` `deepseek-v4-flash` (`config.py:237`) | 4096 tokens, temperature 0.2 (`runtime.py:66`, `:70`) | OFF: `specialist_enabled` is False, "OFF by operator ruling 2026-07-30: signals must not require an LLM" (`config.py:239-242`, mechanism) |
| 11 | Signal confirmation | `orchestrator.py:3578-3618` `check_confirmation`; prompt `prompt_builder.py:711-733` | None | Micro chain | 4096 tokens, temperature 0.7 | Dead: no caller in any `.py` file, tests and scripts included (observed, grep) |
| 12 | Offline judge | `ai/eval.py:1-40` `BriefJudge`, `SignalJudge` | Manual script run | Configurable | n/a | Offline only: imported by `scripts/eval_macro_briefs.py`, `scripts/eval_signals.py` and tests (observed, grep) |
| 13 | Telegram inbound | `telegram/bot.py:126-130` handlers; `/signal_stats` at `:511-578` | Telegram messages | None | n/a | No handler calls an LLM (mechanism). The thread-input handlers at `:419-509` are unreachable, as `AGENTS.md` records |
| 14 | Chat or Q&A | None found | n/a | n/a | n/a | No chat action in `_handle_client_message` (`server.py:1303-1359`) or `_dispatch_history_action` (`:1460-1586`); no chat UI in `frontend/src` (observed, grep) |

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
| `get_summary` | `indicators/liquidity/dynamics.py:851` | The only `get_summary` found | observed, grep |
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
| Normal movement for the stop | Trader manual 9.3 stop floors, measured (`docs/trader-manual/chapters/09-getting-in-managing-getting-out.md:605-609`) | Not in code as a reusable check (to confirm in Part 2 reads) | observed |
| Base rates for the setup | No edge: D595 (`docs/work-inventory.md:600`) and D597 (`:598`). Time-of-day availability: "the clock is a filter and never a signal" (`docs/market-dynamics-ledger.md:7395`), usable window 12:00 to 15:00Z (`:7404`). Random-entry baseline in trader manual 9.4 (`09-getting-in-managing-getting-out.md:584-590`) | No per-setup base rate exists, because no setup list exists (section 9) | measured, observed |
| A guard against invented numbers | Narrative placeholder binding and validator (section 5) | Extend to a chat reply: every number in the reply must be a bound fact or the user's own number; add the role check the validator lacks | mechanism |
| A fact block for the user's idea | `_format_active_position` pattern (`prompt_builder.py:2295-2338`) | A sibling block for a proposed trade | mechanism |
| A confirmation analogue | `check_confirmation` (`orchestrator.py:3578-3618`), dead and fragile (F3, F4) | Do not reuse as is | mechanism, observed |
| The week or day ahead | Weekly prompt asks for "Key levels and scenarios to watch next week" (`prompt_builder.py:705`); daily prompt says "never guess or invent a level" (`:574-576`) | The calendar context is 4 hours (`context_engine.py:243-244`); no guard on numbers (failure 10) | mechanism |
| A record of each exchange | None | A table for questions, bound facts, model, tokens and latency; `market_briefs` lacks those columns | mechanism |
| A link to the trader's own trades | `journal_positions` exists (`docs/trade-journal-review-2026-09-08.md:294-306`) | Join an idea to the position it became | observed |

---

## 8. Procedures in the manuals and task files

Part 2 in progress. Rows below are from files already read.

| Item | Where | What it is | Labels in the source | Used anywhere? |
|---|---|---|---|---|
| Context, positioning, confirmation (CPC) | Trader manual 7.1 (`chapters/07-building-a-trade-idea.md:29-45`) | Three questions in a fixed order; "A confirmation without context and positioning is not a signal" | "This whole chapter is method, not evidence" (`:458-460`); from one trader's practice (`:467-468`) | Not in any tool (observed) |
| Idea statement | 7.6 (`:334-351`) | "Because [context], I expect price to [do what] at [where], and I will act when [confirmation]. I am wrong if [what]." | Method | Not in any tool |
| Two lists: liked and disliked | 7.6 (`:353-397`) | Written before acting; a gate, never a size input: "An objection you cannot answer is a reason not to take the trade" (`:368-369`) | From one trader's records; the manual changed it from a sizing input to a gate on purpose (`:483-489`) | The operator's own practice (`sources/operator-trade-journal-extract.md:66`, to read) |
| What changed in the last hour | 7.7 (`:408-412`) | Say what changed before acting | From one trader's records (`:470-474`) | No |
| Sitting out, in writing | 7.8 (`:444-452`) | A no-trade day needs a written reason | From one trader's records | No |
| The test before you enter | Trader manual 9.11 (`chapters/09-getting-in-managing-getting-out.md:575-599`) | Eight questions: invalidation beyond normal movement, target named as structure, target in stops and breakeven rate, the random-entry bar (gold long 46.9%, short 53.1%), contracts, one or two parts, time limit, what else is held | The stop floors and baseline are measured on the project's data (`:605-621`); the time exit is convention, and the 3-hour limit is "not even convention" (`:642-647`) | No |
| Supplied numbers are information | 9.10 (`:558-571`), 10.7 (`chapters/10-risk-and-survival.md:326-344`), 11.3 (`chapters/11-working-with-machine-information.md:68-95`) | A supplied stop may be a default; "A check that always passes is not a check" | Observed about machine output (`11-working-with-machine-information.md:136-138`) | No |
| Four questions before the order | Trader manual 10.8 (`chapters/10-risk-and-survival.md:348-366`) | Invalidation beyond normal movement, loss as the current fraction, open-risk cap, can you see the market | Convention (`:387-389`) | No |
| How to weigh written machine commentary | 11.3 (`11-working-with-machine-information.md:86-90`) | "read the reasoning and not the conclusion"; prose is more persuasive than a number without being better evidence | Convention and reasoning (`:140-142`) | Bears directly on an AI chat |
| Session routine | 11.5 (`:119-130`) | Before: area, obvious prices, options, hour type, then the context sentence before any signal. After: which CPC step was wrong | Convention (`:140-142`) | No |
| What to write down | Trader manual 12.10 (`chapters/12-trading-psychology.md:417-440`) | Four lines per trade (context written first, invalidation, outcome box, anything off-plan) and one line per session; review weekly | Convention; the run arithmetic is measured (`:487-506`) | No |
| Desk protocol: before the session | Risk manual 15.2 (`docs/risk-manual/chapters/15-the-desk-protocol.md:50-68`) | Six checks: equity, daily limit, distance to the floor, noise floor per product, reset time and calendar; monthly re-measure of the noise floor | "Reasoned, carrying no numbers of its own" (`:213-214`) | No |
| Desk protocol: before each trade | 15.3 (`:72-102`) | Six account questions (trade number, other position, headroom, three sizes, stop outside the noise floor, time to the reset), then size by the smallest of three | Borrowed figures from chapters 4, 6, 7, 9 (`:216-220`) | No |
| Desk protocol: during the trade | 15.4 (`:106-124`) | Four rules: never move the stop against you, no cut at a quarter, may cut past half to nine tenths, hold past nine tenths | From chapter 9's bands (`:219-220`) | No |
| Desk protocol: after the session | 15.5 (`:128-136`) | Closing equity, movements that were not trades, rule breaks, fill in the log | Reasoned | No |
| The log | 15.6 (`:140-184`) | Per-trade fields (12) and per-day fields (5), with "worst point, in units of risk" as the field that matters | "Not measured: whether keeping this log improves anything" (`:227-230`) | The MT5 journal carries some fields (to map) |
| Weekly review | 15.7 (`:188-207`) | Five items: fourth trades, size against the rule, worst-point rate, rule-break sentences, distance to the floor | Reasoned | No |
| Trade journal review | `docs/trade-journal-review-2026-09-08.md` | 18 GC trades on an evaluation account: net -889.11, win rate 4 of 18, profit factor 0.432 (`:94-108`); no edge, MFE 12.09 against MAE 12.32 (`:143-169`); 7 of 14 losses over the R budget (`:185-198`); the platform said MECH_WAIT 67 times and was not in the loop (`:228-254`) | Mostly measured; the drawdown rule is "not measured and it matters" (`:120-127`) | One-off review |
| Journal recommendations | Same file, `:264-290` | Settle the drawdown rule; trade 0.01 lots until an edge is measured; "No entry without a written pre-trade line: direction, entry, stop, target, and the reason" (`:274-277`); one trade per direction per session (`:278-279`); stop guidance from median adverse excursion 6.3, p75 10.1 (`:280-283`); 15 of 18 entries fell outside the COMEX cash session (`:284-286`) | Recommendations over measured findings | Not adopted in any tool (observed) |

---

## 9. What is missing

Not written yet (NEXT 4).

---

## 10. Findings finished but unapplied

This leg may edit only this report, so each finding is written as a finished change for the
operator or the parent session to apply.

| # | Finding | Status |
|---|---|---|
| F1 | The dashboard's on-demand brief calls `generate_brief_result` without `mech_override` (`server.py:1588-1634`), so it takes the LLM brain path even when the system runs in mech mode | To verify before stating the fix (NEXT 2) |
| F2 | `MockDataSource.ts:217-218` answers `generate_brief` with `{briefId, status: 'queued'}`, while the server sends no reply (`server.py:1316-1319`) | To verify against the real client call site (NEXT 2) |
| F3 | `check_confirmation` reads any reply containing "CONFIRMED" as confirmed, so "NOT CONFIRMED" confirms (`orchestrator.py:3608`) | Latent: the method has no caller (observed). Pre-existing dead code, so it is reported and not deleted |
| F4 | `build_confirmation_prompt` passes only `signal_type`, `entry_price` and `timestamp` (`prompt_builder.py:719-720`) yet tells the model to "Reference the original invalidation conditions and check each one" (`:730`) | Latent, same dead path |
| F5 | Daily and weekly LLM briefs have no guard against invented numbers (`output_quality.py:213-255`) | Gap against the 2026-09-07 ruling; a design decision, not a bug fix |
| F6 | Brief model, tokens and latency are never persisted (`booksmart_data_models.py:344-359`) | Gap; needed before any chat cost can be measured |
