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
