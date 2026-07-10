# OPERATOR TODO — Symbol-Agnostic BookSmart

_Implementation is being carried out by Claude (Opus 4.8) while you slept, per the symbol-agnostic
plan reconciled to this repo's current state. GC runs on its **parity profile using your existing
real IDs** (no action needed for GC). ES/NQ ship with **placeholder IDs + `mode: observe`** — they run
the full pipeline but never broadcast. Nothing below blocks the code build; these are the human-only
steps I deliberately deferred. I'll append per-WP flagged items as implementation proceeds._

## A. Telegram provisioning — unblocks ES/NQ delivery + the slim topology (plan A.6)
To move ES/NQ off placeholders and onto the slim per-asset topology:
1. **BotFather:** create 2 new bots (ES bot, NQ bot); GC keeps its existing bot. Record all 3 tokens.
2. **One supergroup** (Topics enabled) with topics: `gc-briefs`, `gc-signals`, `es-briefs`, `es-signals`,
   `nq-briefs`, `nq-signals`, `news` (shared). Record the 7 topic thread IDs + the supergroup chat ID.
3. **One monitoring group** (shared by all products). Record its chat ID.
4. Make all 3 bots **admins** of both groups; enable privacy-off / admin so plain-text commands route.
5. Put tokens in **per-service env** (`TELEGRAM_BOT_TOKEN` per process). Never in repo or chat.
6. Fill IDs into `config/profiles/es-draft.yaml`, `config/profiles/nq-draft.yaml`
   (`delivery.chat_id`, `delivery.threads.*`, `delivery.monitoring_chat_id`) and the GC slim-topology
   profile edit. Placeholder lines are marked `# TODO-OPERATOR`.

## B. Ratify the decisions I took to stay unblocked (override any you dislike)
- **OD-1 killzones — DROPPED entirely.** No Python killzone config surface remained in this repo
  (the 14-slot machinery was already removed); the 4-band UTC session classifier serves all products.
  The ES calibration §5 "killzone remap" has no code target → treated as a **non-goal**.
- **OD-2 retention.** Migration `0020` raises `bbo_quotes` + depth/mbp snapshots → 90d and extends
  `delta_metrics` → 120d. It **leaves `trades` and `options_trades` at their current 730d** — I did
  NOT shrink your calibration corpus (irreversible). Plan decision-16 says "90d raw"; **confirm whether
  `trades` should shrink to 90d BEFORE the migration runs.**
- **OD-7 `_SESSION_GROUP_SPANS`** stays a GC-tuned module constant; revisit per-product after the soak.

## C. Hard stops — I will NOT do these; only you trigger them
- **Execute migration `0020` against prod** (`D:/booksmart-data`) — run only in the dark window against
  a fresh backup. I author + test it (up/down + scratch DB); I do not run it against prod.
- Any **`mode: live` flip**, **GC relaunch**, or **launching a live-data ES/NQ observe soak**.
- Setting `CBOE_BASE_URL` to the free gflows endpoint / launching any ES/NQ soak **is your recorded ToS
  acceptance** (OD-5). The paid same-shape endpoint is the compliant path. The adapter is endpoint-agnostic.

## D. Deploy-window config refresh
- `RITHMIC_INSTRUMENTS` / `RITHMIC_FRONT_MONTH_TRACK`: refresh concrete contracts (e.g. GCQ6/ESU6/NQU6
  as-of 2026-07 — verify the live front months at deploy).
- **Re-verify `alembic heads`** right before running `0020` (more cleanup migrations may have landed).

## E. Branch / merge (OD-6)
- Merging `remove-buysell-program` + the symbol-agnostic branch to `main` is your call after reviewing
  the GC byte-equivalence / parity evidence.

---
_Per-WP flagged items (appended as work proceeds):_

## F. Per-WP review records
- **WP1d (silent defaults + prompt frame) — two decisions for the mandatory review:**
  1. **`ProductProse` introduced early.** The spine assigns the `<frame>` to WP1d but the prompt
     pack (§1.3) owns `spec.prose` in WP4. To render the frame from the spec byte-identically I added
     `ProductProse` now with only the two frame fields (`frame_descriptor`, `frame_tick_line`),
     transcribed verbatim from pack §2.1. WP4 extends this same dataclass with the nine persona
     strings + `vocab_tokens`. The four `_GOLDEN_*` prompt hashes did NOT move.
  2. **`volume_profile/tracker.py` uses a neutral default, not `require config`.** The plan says
     "require config" for both `for_gold()` sites, but `VolumeProfileConfig.for_gold()` is identical
     to the dataclass defaults (no gold-specific values), so requiring config would break ~40 passing
     unit tests for zero de-gold benefit. I replaced the silent preset with `VolumeProfileConfig()` —
     removes the `for_gold` reference (WP9 grep gate) with identical behaviour. `heatmap.py` (a genuine
     GC preset) DOES require config (raises), as specified.
- **WP2 (AnalysisTemplate + loader) — decisions + WP3 handoff:**
  1. **Template applied at RUNTIME now.** `main.py` resolves the active product early and loads
     `config/templates/<product_id>-default.yaml` (GC → `gc-default.yaml`), then `apply_template`
     runs the three mutators + the defaults-audit log, and the template is threaded into the five
     factories / FlowAbsorption / LargeTradeTracker / brief titles. **WP3 supersedes only the template
     SOURCE** (profile-selected `profile.template` instead of the active-product default); the
     `apply_template` + call-site threading is reused unchanged.
  2. **Schema LOCKED incl. ES/NQ extensions.** `products/templates.py` encodes the full locked schema
     (plan §WP2): the absorption/svi/heatmap extension keys + new `cob`/`tier`/`cross_context`
     sections. `gc-default.yaml` OMITS them (dataclass defaults are GC-correct). WP2 WIRES only the
     task's surfaces (5 factories, `flow_absorption`, the 2 `concentration` sites, 3 mutators, brief
     titles, `options_engine.fetch_interval_min` loader-test). `cob`/`tier`/`uoa`/`options_policy`/
     `cross_context` are schema-only (loadable, validated) until their consuming WP wires them (WP7b/
     WP7c/WP7d/WP8) — no template-schema churn expected there.
  3. **`options_engine.fetch_interval_min: 30` is carried + loader-tested only.** The real consumer
     (`main.py:2743` hardcoded 30) is wired to read it in WP7b, not here; the pin is excluded from the
     golden fixture (dataclass defaults are 20).
  4. **Decision 12 default-pinning verified.** HeatmapConfig (8 fields) + SVIConfig
     (`directional_min_buckets`) dataclass defaults were re-pinned to the GC (fixture) values and
     `for_gold/for_es/for_nq` deleted; measured zero net-new failures across the liquidity/SVI suites.
     The defaults-audit INFO log ships in the first WP2 commit (inside `apply_template`).
- **WP3 (SessionProfile + mandatory BOOKSMART_PROFILE) — NON-BLOCKING review record (gate green, proceeded):**
  - **Gate outputs.** Full baseline: **zero net-new** failures (135 fail/err == baseline, byte-for-byte;
    none removed). Golden config fixture **untouched** (Δ4 changes no config values). Ruff **no-new**
    (only the pre-existing `main.py:1892` F841 remains). 20 new WP3 tests pass (`tests/test_session_profile.py`).
    `graphify update .` run.
  - **GC byte-identity proof (3 ways).** (a) Resolving `config/profiles/gc.yaml` → its selected template
    (`gc-default.yaml`) → the six merge factories is byte-equal to the WP0 fixture (`test_profile_template_
    factories_byte_equal_fixture`); (b) the profile's chat id + 15 thread ids equal today's `TelegramConfig`
    defaults (`test_profile_delivery_map_matches_telegram_config_defaults`) → GC Telegram delivery unchanged;
    (c) the recorder's COMEX-scoped tick subjects (`rithmic.{trade,bbo,mbp}.*.COMEX`) capture the identical
    row set the old `rithmic.{dt}.>` wildcard did (only COMEX flows on GC's bridge).
  - **Decisions taken (spec-supported).**
    1. **Recorder capture scope = exchange-token subject scope** for the futures ticks (trade/bbo/mbp), driven
       by `ProductSpec.exchange`. `rithmic.options.trade.>` was left a wildcard — the options wildcard-capture
       parse-gate is WP7b (§5.7 point 4), and GC options are the only options on GC's bridge. Byte-identical
       for GC; cleanly separates a COMEX process from a CME process on the shared spine.
    2. **`group_id` now comes from `profile.delivery.chat_id`** (per plan A.3/decision 12); the per-product bot
       TOKEN + `delta_returns_mode` still come from env (`TelegramConfig`). GC chat id matches the old default.
    3. **Front-month resolution stays env-driven.** The profile drives spec/template/delivery/mode; the concrete
       active contract still comes from `RITHMIC_ROOT_SYMBOL`/`RITHMIC_INSTRUMENTS` (`ActiveInstrumentProvider`),
       which you refresh at deploy (§D). For GC both resolve GC — keep them consistent per product at deploy.
    4. **Profile schema is forward-locked.** `delivery.{tag_messages, monitoring_chat_id}` and
       `features.{uoa, cross_context}` are parsed + validated now (so the WP8 ES/NQ + A.6 slim profiles load
       without schema churn) but consumed by their WP (WP7b/WP7d/WP8). `tag_messages` prefixing is NOT wired
       into the bot yet — ES/NQ ship `mode: observe`, which suppresses every send, so it is never rendered
       until a shared-chat product goes live (deploy).

## H. Optional cleanups (non-blocking)
- **WP3 recorder capture dedup — same-exchange residual.** The recorder now scopes futures-tick capture by
  the instance's exchange (`rithmic.{trade,bbo,mbp}.*.{exchange}`), so a COMEX process (GC) and a CME process
  never double-write across exchanges. ES and NQ, however, **share CME** — exchange-token scoping cannot
  separate them at the NATS-subject level (the symbol is one opaque token; `*` matches a whole token, so
  there is no root-prefix wildcard). When ES and NQ run as two live CME processes on the shared spine, each
  would capture BOTH ES and NQ ticks → 2× rows for those two. Fully solving it needs per-front-month
  subscription (roll-aware) or an application-level instrument filter — deferred to WP8/deploy. Until then the
  ES/NQ stacks are `mode: observe` (WP8) and the concern is inert. Options capture is likewise still a wildcard
  (`rithmic.options.trade.>`) — its parse-gate is WP7b (§5.7 point 4).
- **WP4 — shared specialists still carry dead Buy/Sell-Program references.** OD-3 scrubbed only the top-level
  macro/trader/options skills (mirroring the on-branch `trader_expert.md`); the six shared
  `skills/specialists/*.md` were deliberately NOT scrubbed, because the WP4 GC byte-identity gate pins them to
  today's bytes (a scrub would move them). Residual program mentions remain (e.g. `cumulative_delta.md`,
  `svi.md`, `large_trades.md`, `liquidity.md`, `volume_profile.md`, `options.md`). Scrubbing them is a separate
  follow-up that MUST land together with a golden-prompt-hash + specialist-SHA refresh (the WP4 gate SHAs in
  `tests/ai/test_wp4_prompt_byte_identity.py` re-pin in the same commit) — do not fold it into token wiring.
