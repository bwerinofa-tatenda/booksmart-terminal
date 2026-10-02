# Judgement and decision district research (against 777361c0)
STATUS: complete

Tally: 46 claims checked. 26 hold, 13 changed, 1 gone, 6 can't tell from the tree.
Edges: 22 checked. 13 hold, 3 don't exist as drawn, 6 exist in code but are dormant on the live path.

**The headline for the redraw.** Since the atlas was written the district stopped being a set of
model calls. The specialists are switched off, a set of pure classifiers reads the context
directly, a pure rule function writes the directive, and a mechanical builder makes the trade
candidate. On that path no model is called between the context and the signal, and the veto is
skipped. The model still writes the market, daily and weekly briefs. All paths below are under
`src/booksmart/` unless they start with another top-level directory.

**What the tree can't settle.** Three switches live in `.env.prod`, which this leg may not open:
`AI_MECH_DIMENSIONS_ENABLED`, `AI_MECH_CANDIDATE_ENABLED`, `AI_NARRATIVE_ENABLED`. Their code
defaults are all `False` (`config.py:303`, `:308`, and `narrative_enabled`). The record says:
both mech switches were set `true` and `AI_BRIEF_MODE` set to `mech` on 2026-08-05
(`docs/mech-sprint-decision-log.md` section 10, D33); the narrative switch was measured `False`
in all three containers on 2026-09-23 (`docs/work-inventory.md` D598). I found no later record
that changes either. `AI_SPECIALIST_ENABLED: "false"` is in the tree (`docker-compose.yml:18`,
`:109`, `:173`). The one command that settles all of it, from the operator:
`docker compose exec booksmart python -c "from booksmart.config import load_ai_config as l; c=l(); print(c.brief_mode, c.mech_dimensions_enabled, c.mech_candidate_enabled, c.specialist_enabled, c.narrative_enabled, c.signal_shadow_enabled, c.brief_model)"`.

---

## Node: ctx (context engine)

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| It pulls rather than listens | holds | `build_context` calls each tracker's accessor | `ai/context_engine.py:120-267` |
| Reads delta state | holds | | `context_engine.py` `delta.get_state` |
| Reads recent absorption events | holds | also recent sweeps (`get_recent_sweeps`) | same function |
| Reads the signed-imbalance reading | holds | `svi_tracker.get_current_state` | same function |
| Reads "liquidity markers of the last ten minutes" | changed | No accessor of that shape. It takes the heatmap summary: key levels, targets, dynamics, regime, recently removed levels, absorption at levels, resting blocks, and a ranked target list (`rank_targets`, `admit_far_stacks`) | same function |
| Reads the current killzone | holds | session from the killzone scheduler | same function |
| Reads latest option snapshot and hedging pressure | holds | plus a same-day-expiry block (`options_0dte`) | same function |
| The list of what it reads (as a whole) | changed | Missing from the atlas: volume profile state, **candles** (`candle_reader.get_state`), large trades, level reaction, calendar for the next four hours, holiday state, the previous session's recap, and a freshness stamp per section (`_freshness_meta`) | `context_engine.py:88-114` (constructor), `:147-148` (candles) |
| cond: indicators are read twice (pulled here, published on the bus) | holds | | pull here; bus subscribers in `websocket/server.py:110-137` |

Edges:
- svi, delta, liq, vp, absorb, large → ctx "reading": hold.
- kz → ctx, optfeeds → ctx, orch → ctx "conducts": hold. `main.py:6010` also calls `build_context` directly from the live signal loop.
- news → ctx: holds as the calendar read (`calendar.get_upcoming(hours=4)`); no news headlines are read here.
- **uoa → ctx: does not exist.** `context_engine.py` has no match for `uoa` (grep, case-insensitive, zero matches; the healthy case for a wired tracker is a constructor argument, as `candle_reader` has). Unusual options activity joins later, in `ai/orchestrator.py:1349-1354` (prompt text, model path only) and `:1782-1785` (`uoa_bias` stamped on the stored signal).
- **conc → ctx: does not exist.** Zero matches for `concentration` in `context_engine.py`.
- **ice → ctx: does not exist as its own read.** Zero matches for `iceberg` or `refill`. Refill detection lives inside the liquidity package (AGENTS.md, D358) and reaches the context only as part of the heatmap summary.
- **New edge: candles → ctx** (`main.py:3388` passes `candle_reader`).

Proposed text.
- does: "Builds one snapshot of the market for whoever is about to judge it. It asks each indicator for its current reading instead of listening to their events: delta, absorption and sweeps, signed imbalance, volume profile, closed candles, large trades, the book's key levels and ranked targets, level reactions, options positioning, the calendar and the current session. Every section carries a freshness stamp so a stale reading can be told from a quiet market."
- built: "`ContextEngine.build_context` in `ai/context_engine.py`. Twelve injected readers (`:88-114`). Returns a plain dict; `_freshness_meta` stamps section ages; `on_session_change` captures the previous session's recap."
- cond: keep the "read twice" note. Add note: "Unusual options activity and concentration are not in the snapshot."

## Node: orch (orchestrator, spine)

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| It is the conductor (`ai/orchestrator.py`) | holds | 4,459 lines | file |
| Publishes signal-created and signal-updated | holds | `SignalGenerated` at `orchestrator.py:1841`; `SignalUpdated` at `:1261`, `:4208`, `:4237` | read |
| There are three of these | holds | `orchestrator` (`main.py:3413`), `shadow_orchestrator` (`:3460-3508`), `specialist_shadow_orchestrator` (`:3559`) | read |
| The staging one ships dark behind a flag with a private event bus | holds (code); deployed value can't tell | `if ai_config.signal_shadow_enabled`, default `False` (`config.py`), own `EventBus`, staging tables, reads prod's cached brief | `main.py:3460-3508` |
| A third, named shadow, is always constructed | holds | | `main.py:3559` |
| The third is the only thing producing the production bias | holds | comment "the SOLE production bias path"; `generate_bias_brief` calls `specialist_shadow_orchestrator.generate_specialist_live_bias` | `main.py:4168`, `:4192` |

Edges: orch → ctx holds. orch → bus "signal created" holds, and "signal updated" too.

Proposed text.
- does: "Runs the judgement. One instance builds the bias: it takes the snapshot, classifies it, counts the votes and writes the directive. A second instance, the production one, turns that directive into a trade every signal slot and publishes it. A third is a staging copy that is off unless a flag turns it on."
- built: add "`_build_specialist_bias_cycle` (`:2650-2939`) is the bias cycle; `generate_signal` (`:1277-1909`) is the signal slot; `_build_mech_candidate` (`:3643`) and `_apply_mechanical_geometry` (`:3901`) make the trade without a model."
- cond: keep `dark` for the staging instance. Reword the third: "The instance named `specialist_shadow_orchestrator` is not a shadow. It is the only producer of the live bias, and since the mech sprint what it runs is code, not models. The name is residue." Add `note`: "Operator ruling 2026-09-28: features ship live, never in shadow mode (`tasks/operator-rulings.md`, '2026-09-28, nothing is implemented in shadow mode'). The staging orchestrator predates it."

## Node: prompt (prompt builder)

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| `_build_skills_paths` reads `ai.skills` of the product template | holds | maps `market_macro`, `trader_expert`, `options_flow` to template fields `macro`, `trader`, `options` | `ai/prompt_builder.py:121-125`, `:299-310`; `config/templates/gc-default.yaml:146-150`, `es-draft.yaml:161-165`, `nq-draft.yaml:169-173` |
| `_load_skill` loads and caches | holds | a name with no template path falls back to `skills/<name>.md`, which is how `specialists/<key>` resolves | `prompt_builder.py:326-353` |
| A missing or empty skill raises (it used to return empty; 83,461 characters to 628) | holds | `FileNotFoundError` for both | `prompt_builder.py:330-351` |
| Unresolved `{{token}}` raises | holds | `ValueError` | `prompt_builder.py:312-324` |
| Role: it builds the system prompt the specialists and the signal run on | changed | Still true in code. On the live path the signal slot no longer builds a signal prompt, and the specialists aren't called, so the builder's live work is the brief prompts (market, daily, weekly) and the optional narrative | `orchestrator.py` `generate_signal` mech branch; `prompt_builder.py:463`, `:561`, `:639` |

`inside` steps: the five (resolve template, read skill paths, load each skill, substitute tokens,
assemble) are still the real order. One precision: steps 1 and 2 happen once at construction
(`__init__`, `:244-266`), the rest per call, and a loaded skill is cached for the life of the process.

Edges: ctx → prompt, skills → prompt, profiles → prompt hold. prompt → spec "system prompt" exists
in code and is dormant (specialists off). The edge sample "83,461 characters = trader_expert +
market_macro + options_flow + snapshot" describes the model signal prompt, which the mech path
doesn't build.

Proposed cond addition (`note`): "With the mechanical candidate on, no signal prompt is built.
The skills still drive every brief the model writes."

## Node: skills

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| `skills/{es,gc,nq}/{market_macro,options_flow,trader_expert}.md` | holds | | directory listing |
| "plus six shared files under `skills/specialists/`" | changed | **Seven**: `candles.md`, `cumulative_delta.md`, `large_trades.md`, `liquidity.md`, `options.md`, `svi.md`, `volume_profile.md`. `candles.md` arrived with D617 | directory listing; `docs/work-inventory.md` D617 |
| cond: bind-mounted live; an edit is a deploy | holds | read once and cached per process | AGENTS.md "Premise traps" |

Proposed cond addition (`note`): "The seven specialist files are loaded only when a model
specialist runs, and those are switched off. A comment in `prompt_builder.py:114` still says six."

## Node: spec (the specialists)

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| Several narrow analysts, each a prompt plus a parser | changed | The roster is seven keys: `svi`, `cumulative_delta`, `liquidity`, `volume_profile`, `large_trades`, `options`, `candles`. The model version (`SpecialistRuntime`) is still in the tree and is switched off. What runs is seven pure classifiers, one per key | `ai/specialists/registry.py:29-37`; `ai/mech_dimensions.py:1064-1072`; `docker-compose.yml:18,109,173` |
| Retired ones are still keyed in the repository module | changed | I found no retired keys there. `signals/repository.py:1100-1101` imports the roster from the registry so that retired keys stay out of the counts | read |
| Startup runs a reachability probe and raises rather than starting degraded | changed | The probe is skipped when specialists are off and the mechanical dimensions are on (`main.py:3624-3629`); otherwise a failed probe is still fatal (`:3639-3645`) | read |
| cond: they survive on free fallback routes at the gateway | gone | Not invoked. `_build_specialist_bias_cycle` takes the `_build_mech_panel` branch (provider `mech`, model `mech-dimensions-v1`) when `specialists_enabled` is false | `orchestrator.py:2650-2939` |
| cond: a chain reports the first leg's error as the last leg's cause | holds | still true of any model chain; no longer about this node | AGENTS.md "Premise traps" |

Edges: prompt → spec, spec → model, model → spec exist in code and are dormant. spec → fusion
"finding" holds, but the sample's `confidence 0.62` is wrong for today: a mechanical finding
carries `confidence=None` and `trajectory=None`. spec → pg "attempts" is mislabelled: findings go
to the staging findings table (`save_staging_specialist_findings`, `orchestrator.py:2710`;
`signals/repository.py:613`); attempts are written by the signal slot, not here.

Proposed text.
- name: "The readers" or "The dimensions" (the word specialist now names the roster, not a model).
- does: "Seven narrow readers, one per kind of evidence: signed imbalance, cumulative delta, the book, volume profile, large trades, options, and closed candles. Each looks at its own part of the snapshot and returns a state, a lean (long, short or neutral) and one sentence. They are plain code now; the model versions were switched off in August. A reader with nothing to read says so with a typed deferral instead of guessing."
- built: "`ai/mech_dimensions.py`: `CLASSIFIERS` (seven), `classify_panel_findings` always returns every key. Pure: no I/O, no clock, no model. The model path, `ai/specialists/runtime.py` `SpecialistRuntime`, is kept and gated by `AI_SPECIALIST_ENABLED` (pinned `false` in compose)."
- files: `ai/mech_dimensions.py`, `ai/specialists/registry.py`, `ai/specialists/contract.py`, `ai/specialists/runtime.py`.
- cond:
  - `warn`: "Volume profile never votes. Its classifier has no implemented rule and always defers (`developing_va_unimplemented`), and fusion leaves it out by design (`fusion.py:33-41`)."
  - `note`: "The candle reader's lean is the latest closed 30-minute candle; its state is how the last 4-hour candle relates to the 30-minute one. A payload older than 7,200 seconds defers as stale (`mech_dimensions.py:985`, `:1027-1057`). Live 2026-09-28 (D617)."
  - `note`: "A classifier that crashes is recorded as `classifier_error`, not as an empty market, so a broken reader can be told from a quiet one."
  - `ok`: "The startup probe that used to stop the process when no model answered is skipped while the readers are mechanical."

## Node: model (model driver)

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| Chain: Claude, then DeepSeek, then Grok, then Gemini, then OpenRouter | changed | `DEFAULT_FALLBACK_ORDER = ["deepseek", "alibaba", "claude", "grok", "gemini", "openrouter"]`; a sixth provider, Alibaba, exists. The orchestrator builds its own chain per call: the primary three times (one try plus two retries), then the configured fallback models (`model@provider`), then the provider's alternate models (DeepSeek: `deepseek-v4-pro`, `deepseek-v4-flash`, `deepseek-chat`), then a cross-provider step | `ai/providers.py:733`, `:605`; `orchestrator.py:629-694` |
| A standard response shape | holds | `AIResponse` | `providers.py:162` |
| cond: two of three provider legs are dead; only the free gateway route serves | can't tell | Later record: D596 measured one live call from the GC container served as `deepseek-flash` at `high` on 2026-09-23, so the paid DeepSeek leg was alive then. Settle with a current `docker compose logs --tail 200 booksmart` read for the provider on a brief | `docs/work-inventory.md` D596 |
| cond: dark six days when the specialist switch was off | holds (history) | zero signals 2026-07-30 to 2026-08-04 | `docs/mech-sprint-decision-log.md` sections 10 and 11 |

Proposed text.
- does: "Sends a prompt to a model and brings back one standard answer, trying the next model when one fails. Since the readers and the directive became code, it is used for the written briefs (market, daily, weekly), for the optional narrative paragraph, and for the old model signal path if that is ever switched back on."
- built: "`ai/providers.py`: six providers (DeepSeek, Alibaba, Claude, Grok, Gemini, OpenRouter), each registered only if its key is present. `orchestrator._build_attempt_chain` orders the attempts. The brief model is `deepseek-flash` (DeepSeek V4.1 Flash) at `high` effort since 2026-09-23 (D596); code defaults are `deepseek-v4-pro`."
- cond: replace the "two of three legs dead" entry with `note`: "Brief model moved to DeepSeek V4.1 Flash on 2026-09-23 (D596). After three tries it falls to two free OpenRouter models, then to the older DeepSeek models." Keep the six-day outage as history, reworded: "The outage of 2026-07-30 to 2026-08-04 is why the mechanical path exists: with the model specialists off and nothing in their place, no signal was produced."

## Node: fusion ("The directive")

The atlas node covers two things that are separate in the tree: the vote count (`fusion.py`) and
the rules (`mech_directive.py`). The redraw can keep one node or split it; the facts are below.

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| Eight numbered rules | changed | Nine: R1 to R8 plus R3b (D610) | `ai/mech_directive.py:330-907` |
| The rules read the specialists' findings | changed | They read `SynthInputs`: the vote counts, the per-key findings (mechanical), and facts taken straight from the snapshot (price, value area and point of control, absorption and sweep events, options regime and walls, calendar) plus the regime ladder | `ai/mech_inputs.py:1-50`; `mech_directive.py` `SynthInputs` |
| "Rules over model output rather than over the tape directly" | changed | Reversed. With the mechanical readers on, no model output enters the directive | `mech_dimensions.py:1-30` header; `orchestrator.py:2650-2939` |
| cond: about 96% wait | can't tell | A measured rate from August. Settle with a count over the staging mech directive rows by conviction | `signals/repository.py:989` `save_staging_mech_directive` |
| cond: two specific vetoes | can't tell | same | same |

What the rules do (for the node text): R1 flow into a level that held, wait. R2 flow into a
defended book, wait. R3 price and delta disagree, wait unless it qualifies as a reversal. R3b delta
and price disagree across timeframes, one tier down. R4 the two flow readings disagree, wait. R5
options say mean reversion, one tier down. R6 chop inside value, wait. R7 a sweep into nothing,
capped at weak. R8 stretched too far from value, wait unless the trend carries. Conviction comes
from how many independent dimensions agree: three or more strong, two moderate, one weak, none wait.

The vote: five votable dimensions. Flow (signed imbalance and cumulative delta collapse to one
vote), book liquidity, options, large prints, candles (`fusion.py:31-41`; D617). Volume profile is
context, never a vote.

Edges: spec → fusion holds. fusion → veto "candidate" is dormant on the mech path (the veto is
skipped). fusion → signals "direct" holds and is now the main road: the snapshot's directive goes
to `generate_signal` as `macro_brief_override` with `brief_producer` (`main.py:6031-6038`). The
sample `rules_passed [1,2,4,7]` on veto → signals has no counterpart in the tree.

Proposed text.
- does: "Counts the votes and applies the rules. The five votable dimensions (flow, book, options, large prints, candles) are counted for each side, with the two flow readings collapsed into one vote because they are the same series seen two ways. Nine numbered rules then look for reasons to wait or to step the conviction down. The result is the directive: a side, a conviction, an invalidation, and the evidence lines."
- built: "`ai/specialists/fusion.py` `fuse_panel` (the count), `ai/mech_inputs.py` `build_synth_inputs` (takes the facts the rules need out of the snapshot), `ai/mech_directive.py` `synthesize_directive` (pure and total: it never raises and always returns a directive). `AI_BRIEF_MODE=mech` is the code default (`config.py:328`)."
- files: `ai/specialists/fusion.py`, `ai/mech_inputs.py`, `ai/mech_directive.py`, `ai/dimension_ledger.py`.
- cond: `ok`: "The rules read the tape's own readings, not a model's account of them." Keep the wait-rate entry only with a fresh measurement.

## Node: veto

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| Fails closed for every failure mode: if it cannot answer, nothing is emitted | changed | Three outcomes. Pass: nothing changes. Veto: the signal drops one tier (high to medium, medium to low, low stays low) and is still sent. Could not run: `VETO_UNAVAILABLE`, and under `enforce` the signal is gated as `B0_VETO_UNAVAILABLE`. And the veto does not run at all on a mechanically built candidate (`not mech_produced`) | `orchestrator.py` `_VETO_DOWNGRADE`, `_veto_signal` `:3513-3594`; call site in `generate_signal`; `config.py` `signal_veto_enabled` comment |
| cond: nine of 1,528 | can't tell | A measured count from before the mech candidate. `select count(*) from booksmart_data.signal_attempts where veto_reason is not null and created_at >= '2026-08-05'` would show whether it has fired since | |
| cond: no free fallback leg | can't tell | The veto chain is `_veto_provider`, `_veto_model`, `_veto_fallback_models`, set from the environment | `orchestrator.py:3545-3563` |

Edges: fusion → veto and veto → signals exist in code; on the live path both are bypassed.

Proposed text.
- does: "A second opinion that argues the other side of a proposed trade. It only ever applied to trades a model proposed. A veto lowers the trade one tier; it does not block it. With the trade now built by code, the veto is not called."
- cond: `dark`: "Skipped for every mechanically built candidate, which is every candidate while the mech switch is on. The one hard block it still feeds, B1, needs a fired veto, so B1 can't fire on the mech path either (`signals/emission.py:428-438`)."

## Node: signals (signal engine)

| claim | verdict | corrected fact | evidence |
| --- | --- | --- | --- |
| Recipes offer candidates | holds | Six recipes: trap reversal, defended reversal, break-and-accept continuation, value-edge rejection, absorption held, absorption broken; at most three per direction on the menu | `signals/construction.py:35-55`, `:157` |
| The recipe stop reader takes the required stop off every offered candidate | holds | on the trade's side, skipping candidates whose data was unavailable | `orchestrator.py:3878-3899` |
| cond: the candidate menu is not shadow-only; the anchor moves live stops | holds | `_recipe_stops` feeds `plan_trade_geometry` in every mode; `_geometry_params` deliberately ignores construction's mode | `orchestrator.py:3842-3863`, `:3943-3952` |
| cond: the low-tier cap is a proximity quantum, now preferred and recorded rather than binding | holds | Caps: GC 5 ticks, ES 2, NQ 12. A breach is stamped `stop_cap_exceeded` and the signal still goes | `signals/geometry.py:1-15`, `:472-553`; `construction.py:67-112` |
| cond: it declined 52 of 54 low signals | can't tell | historical count behind D447; not in the tree | |
| `inside`: read directive, build menu, take geometry, apply caps, emit or drop | changed | Two steps are missing and one is misnamed. See the replacement steps below | `orchestrator.py:1277-1909` |

Facts for the node text. Stops come from a strict ladder: a recipe's own stop, then the nearest
structure, then 1.5 times the average true range, then a minimum size. Any stop under the floor
(the larger of the product's minimum first-target distance and half an average true range) is
dropped. Targets are 1, 2 and 3 times the actual risk, with the first target pushed out to the
product minimum (GC 30 ticks, ES 10, NQ 75). `geometry.py:29-49`, `:387-469`.

Edges.
- signals → telegram holds, as a direct call: `_persist_and_deliver_live_signal` → `bot.broadcast_signal` (`main.py:940-992`). A low-tier signal or a first-loop re-emission is stored and not sent.
- signals → ws holds, through the bus: `SignalGenerated` is in the WebSocket server's subscription list (`websocket/server.py:110-123`).
- signals → pg holds: `save_signal` (`signals/repository.py:41`) from `main.py:962`, and one row per slot in `signal_attempts` (`orchestrator.py:2115`), including slots that produced nothing.

Proposed text.
- does: "Turns the directive into a trade, or declines to. Every signal slot it checks the directive still holds against the live market, builds the candidate, places the stop and targets by rule, and then runs the emission decision: hard checks that can stop the trade, and a score that sets its tier. A trade that passes is stored, published and sent. A slot that produces nothing is recorded too, with the reason."
- cond:
  - `ok`: "Emission checks block on all three products since 2026-09-28 (D615): `emission_decision: enforce` in `config/profiles/gc.yaml:22`, `es-draft.yaml:25`, `nq-draft.yaml:25`."
  - `dark`: "`archetype_construction: shadow` on all three. It is the one shadow setting left, and the code refuses `enforce` at startup until the last step of that plan is built (`products/profiles.py:220-224`; D615). Its checks (H5 to H11) are recorded and never block."
  - `warn`: "On the history measured before the switch, enforcing cost ES about two thirds of its decided signals and NQ nearly all (D615)."
  - keep the two existing entries (the menu moves live stops; the low cap is preferred, not binding).

---

## Missing components

1. **Candle reader.** Reads closed candles from stored minute bars on five timeframes (15 minutes to daily) and says who held each one. It is refreshed from the session monitor every 30 seconds and feeds both the seventh reader's vote and the H12 check.
   Files: `indicators/candles/reader.py`, `indicators/candles/model.py`; wired at `main.py:2795`, `:2841`, `:6125`, `:3388`.
   Edges: pg (minute bars) → candles; candles → ctx. Probably belongs in the indicators district; that leg should be told. cond `note`: live 2026-09-28 (D617); the replay before launch found its deny inside one standard error of no effect (22% right on denied against 27% on kept, 32 signals).
2. **Mechanical readers** (`ai/mech_dimensions.py`). Covered above as the replacement for `spec`; if the redraw keeps `spec` for the dormant model path, this needs its own node. Edges: ctx → readers → fusion; readers → pg (staging findings).
3. **Directive inputs distiller** (`ai/mech_inputs.py`). Takes the facts the rules need out of the snapshot, by named key path, and degrades a missing one to "unknown" instead of raising. Edge: ctx → fusion, in addition to spec → fusion. Could be an `inside` step of the directive node instead of a node.
4. **Bias tracker** (`signals/bias_tracker.py`). Parses the directive and checks, at every signal slot, whether its premise still holds, has flipped, or was invalidated without a clear new side. A lapsed premise declines the mechanical candidate (`MECH_BIAS_INVALID`). Edges: fusion → bias tracker → signals; ctx → bias tracker.
5. **Emission decision** (`signals/emission.py`). The last gate before a signal leaves. Hard checks H1 to H4 (complete plan, stop not already breached, entry near price, geometry), H12 (the latest closed 15-minute candle is controlled by the other side), B1 (veto plus corroborated opposition); then a score with a floor of 2.5 and tier lines at 4.0 and 6.5, with the tier capped by how many dimensions agree. Edges: fusion → emission (counts), candles → emission (H12), signals ↔ emission. cond: enforce on all three (D615).
6. **Construction assessor** (`signals/construction.py`, `build_construction_menu`, `assess_construction`). Judges whether a trade is anchored to a fresh machine event with targets on real levels. In shadow: its verdict rides on the stored decision and blocks nothing. It is also the source of the recipe stops, which do act live.
7. **Mechanical candidate builder** (`orchestrator._build_mech_candidate`, `:3643-3758`). Maps conviction to tier one to one (strong to high, moderate to medium, weak to low) and declines with a named reason: no directive, premise lapsed, wait, a same-side position already open, no placeable stop. Could be an `inside` step of `signals`.
8. **Narrative layer** (`ai/narrative.py`, `ai/narrative_validator.py`, `orchestrator._narrate` `:2406-2468`). An optional model paragraph on top of the mechanical brief, kept only if a validator accepts it. In the tree and off (measured `False` 2026-09-23, D598; the switch is the operator's). Only list it if the atlas shows dark components.
9. **Signal attempts ledger** (`signals/attempts.py`). One row per slot with the outcome (emitted, gated, no signal, skipped, pipeline error) and the failed gate. Likely the storage leg's; the edge from this district is orch → pg "attempt".
10. **Episode emission** (`signals/episode_emission.py`, wired at `main.py:3714-3719`). A second way a message reaches the phone and the board: an armed ledger episode is stored with `save_signal` and delivered to Telegram and the WebSocket, carrying a level and a side and no entry, stop or targets. It does not pass through the orchestrator. I did not trace the ledger side; the operations leg read `episodes/runner.py`.

## Proposed inside steps

**signals** (replacement for the existing five):
1. Check the premise. The bias tracker tests the directive against the live snapshot: holds, flipped, or invalidated.
2. Build the candidate. Side from the directive, tier from its conviction; decline if it says wait or a same-side position is open.
3. Place the stop and targets. The stop ladder picks the tightest stop beyond real structure; targets are 1, 2 and 3 times the risk.
4. Decide emission. Hard checks first, then the score and the tier it earns.
5. Store and publish. An id is assigned, the signal is saved, published on the bus and sent; a same-side repeat inside the cooldown is dropped.
6. Record the attempt. Every slot leaves a row, with the gate that stopped it if one did.

**orch** (the bias cycle, `_build_specialist_bias_cycle`):
1. Take the snapshot from the context engine.
2. Run the seven readers and store their findings.
3. Count the votes (`fuse_panel`) and store the panel.
4. Distil the rule inputs and write the directive (`synthesize_directive`).
5. Validate the directive against the code's own count and store the brief.
6. Hand the snapshot (panel, directive, producer) to the signal slots until the next cycle.

**fusion** (the directive):
1. Collapse the flow pair into one vote.
2. Count aligned dimensions for each side, out of five.
3. Check the reversal gate.
4. Apply rules R1 to R8 and R3b, each able to force a wait or step conviction down.
5. Set conviction from the count and attach the invalidation and evidence lines.

**spec** (one reader, using candles as the example):
1. Find its own section of the snapshot; with none, defer as "no own input".
2. Check freshness; too old defers as stale.
3. Name the state from fixed thresholds.
4. Derive the lean (long, short, neutral).
5. Return a finding with one plain sentence and no confidence number.

## Anything else a redraw should know

- **The 11-hop trace is out of date from hop "prompt" on.** Today's hops: ctx → readers → fusion/directive → (bias tracker) → candidate → geometry → emission decision → store → bus/WebSocket and Telegram. No prompt, no model, no veto.
- **The names mislead.** `SpecialistRuntime`, `specialist_shadow_orchestrator`, "Specialist live loop" and `save_staging_*` all name live production code. `staging` tables hold the live findings, panels and briefs of the bias cycle.
- **Stale counts inside the tree**, worth knowing so nobody "corrects" the atlas back: `prompt_builder.py:114` says six specialist files (seven); `runtime.py` docstrings say six keys (seven); `mech_dimensions.py` header says "the six LLM specialists" (seven classifiers); `fusion.py:3` says 7 findings (right).
- **Two cadences.** The bias cycle runs on the brief triggers (hour buckets, session open, manual; `main.py:4159-4192`). The signal slot runs on its own loop and reuses the latest bias snapshot, rebuilding the snapshot of the market each time (`main.py:5989-6038`). A slot with no current bias is recorded as skipped, not as an error.
- **A model can still act on a live signal in one place:** `check_confirmation` (`orchestrator.py:3596-3636`) asks the micro model whether an active signal is confirmed or invalidated. I did not trace whether anything calls it today.
- **Not checked:** the regime ladder internals, `ai/cross_context.py`, `ai/eval.py`, `ai/output_quality.py`, and the daily and weekly brief paths (they may belong to another district).
