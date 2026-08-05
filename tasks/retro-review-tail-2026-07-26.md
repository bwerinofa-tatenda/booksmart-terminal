# Retro adversarial review — unreviewed live-path tail (3eea49b^..7b02584)

**Reviewer:** opus-phase-reviewer (Opus, xhigh) · **Launched:** 2026-07-26 (D70), acting on finding 1 of the Fable doc review
**Scope:** the D55–D69 commit tail that shipped with no recorded independent review — live Telegram emission/delivery path.
**Disposition:** both majors + a fuzz-found third fixed same day in `4034a7f` (splitter progress guarantee, entity-only-part skip, leading-tag advance); both open questions closed by live measurement (TELEGRAM_GROUP_ID correct in all 4 containers; staging rows were stale June experiments — soak evidence lives in staging_mech_directives, accumulating for all 3 products).

---

## Verdict

**fix-first is not required for Sunday — but escalate for the record.** Nothing I found is reachable from any live formatter's output, so 7b02584 is safe to reopen on. However, this range *is* the live emission/delivery path and spans a multi-commit tail with no recorded review, and I found a demonstrable hard-hang in the newest commit. Recommend `opus-reviewer` at `max` as the formal close after Sunday, not before it.

## Cull

**22 raw suspicions → 4 verified + 2 open questions → 16 refuted.**

Refuted (each against actual code or live runtime, not reasoning): parts exceeding `max_chars` after balancing (400-case production-scale fuzz: none); content loss from balancing (none); non-HTML regression (gated on `parse_mode`, tag-free path is byte-identical by construction); `<pre>` reopen semantics; attribute tags spanning 3+ parts (verified a 5-part `<a href>` split, href intact on every part, all ≤ max); fail-closed `group_id` causing a silent total outage (watchdog is the only `src/` reader — grep-verified; main pipeline uses `instance.delivery.chat_id` with the live-mode GAP-1 guard at `profiles.py:316`); undeliverable log unbounded (sits behind the same 600 s `_COOLDOWN_SECONDS` gate as the alert); product scoping blanking the attempts digest (live DB: **all 6,688 attempt rows** are `GCQ6:COMEX`/`NQU6:CME`/`ESU6:CME`/`GCM6:COMEX`, zero NULL/empty); scoping breaking ES↔NQ cross-context (`cross_context.py` uses its own `_read_sibling`, never the signal repo); `get_active_product()` defaulting to `"GC"` in ES/NQ (compose sets `BOOKSMART_PROFILE` on all four services); glyphs breaking a downstream parser or title assertion (no header-prefix parsers exist; 93 telegram tests green; the `<b>` span is unchanged); glyph both-branch coverage (complete for the 4 live categories; the 2 remaining bare titles are KEY LEVELS / DELTA, absent from every profile whitelist); M3 enum totality and None handling (26/26 pairs, no extras, `DEFER_STATE` fallback resolves for all 6 keys, all-None finding renders); `zip(strict=True)` at `history_api.py:1401` (`pairs` is a 1:1 comprehension over `rows` on the line above) and `tracker.py:660` (`len(x) != len(y)` returns early); unescaped `render_table` cells (every one of the 12 call sites is wrapped in `preformatted()`); `deploy.ps1` (advisory, non-fatal, `docs/deploy-notes.md` tracked at HEAD with the `.gitignore` negation present).

## Findings

**[major] `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\src\booksmart\telegram\rendering.py:229-232` — the reopen-prepend has no progress guard, so `split_text` can loop forever.**

The outer loop consumes `split_at` chars and prepends the reopened stack, but nothing asserts `sum(len(tag)) < split_at`. When they are equal the string is reproduced byte-for-byte and the `while len(remaining) > max_chars` loop never terminates. Demonstrated at the production default:

```python
url = "https://example.com/?q=" + "a" * 200
text = "<b><s>" + f'<a href="{url}">' + "\n</a>" + "z" * 9000
split_text(text, max_chars=3900)   # -> HUNG (8 s thread timeout, spins forever)
```

Trace of the cycle (instrumented copy): `it 4  before 4790  after 4790  split_at 6  stack ['b','s']  part '<b><s></s></b>'`. The mechanism: the last whitespace inside the window is the space in `<a href`, the mid-tag guard pulls the cut back to that tag's start, and on a *continuation* part everything before it is exactly the reopened stack. `split_message` is called synchronously from `bot.py:333` inside `_send_to_topic`, so this spins the event loop — the whole product process (feed ingest, WS server, heartbeats) stops, and the only symptom is the watchdog dead-man.

Why it isn't a blocker: it needs a ≥3.9 KB run with no space or newline (or a ~3.9 KB tag). I checked every long-message producer — `format_signal`'s `<pre>` reasoning is prose, news digests are newline-separated, all 12 `render_table` outputs are newline-separated. A 400-case fuzz at `max_chars=3900` with realistic tags and ≤1.2 KB unbroken runs was clean on all four invariants. At `max_chars ≤ 200` it fires constantly (1,244 / 2,000 fuzz cases), so any future caller passing a smaller `max_chars` hangs immediately.

Fix: after computing `rest`, if `len(rest) >= len(remaining)`, emit the part without the reopen (or force `split_at` past the offending tag) — three lines.

**[major] `src/booksmart/telegram/rendering.py:228` — a part can be emitted with zero visible content, which 400s and drops every subsequent part.**

Same code path, weaker trigger (no anchor tag needed): `split_text("<pre>\n" + "z"*9000)` returns `'<pre></pre>'` (11 chars) as part 1. Telegram rejects an entity-only message with `Bad Request: message text is empty`; `bot.py:353-365` catches `BadRequest` and `return False` **before sending the remaining parts**, so one degenerate part discards the entire message rather than just itself. Fuzz found 77 / 2,000 such parts at `max_chars=200`, 0 at 3900 with realistic content. Fix: skip parts whose tag-stripped body is empty.

**[minor] `src/booksmart/signals/repository.py:216-256` — the per-product sequence counter can re-issue an already-used `signal_code` if deployed mid-session.**

`count_signals_for_session` now counts only this product's rows, so the count *drops* relative to the old global one. If GC already emitted in the current session prefix while ES/NQ interleaved, the next codes replay values that already exist for GC. `signal_code` has no unique constraint, and `_active_signals` is keyed by code — the older ACTIVE signal is displaced and silently drops out of the TARGET_HIT/STOP_HIT lifecycle. Verified against the live DB that this is **not** currently armed: no GC signals in 5 days, and the only recent row is `220726ASIA1` (ES). Deploying before Sunday's open (fresh date + session prefix) makes it unreachable. Worth recording as a deploy-ordering precondition, not a code change.

**[minor] `src/booksmart/feeds/nats_feed.py:1057,1062` and `src/booksmart/recorder/capture.py:343,348` — `strict=True` converts a partial MBP frame from truncation into a whole-frame drop, unverifiable while the market is closed.**

The premise checks out: `_on_tick_message` (nats_feed.py:848-878) does wrap the decode, increments `_deserialize_errors` and logs, and tests pin the drop (`test_nats_feed.py:554`, `test_recorder.py:550`). But the blast radius is wider than the mismatched side — a raise discards the ask side too, and the `update_type in (1,2)` CLEAR/NO_BOOK propagation at nats_feed.py:1068. If the bridge emits unequal arrays *systematically* under some Rithmic condition, the order book goes dark and liquidity/absorption/SVI go with it. `docker logs` shows 0 deserialize errors in 20 min, but that is worthless on a closed market. Post-open watch item: check `_deserialize_errors` / the per-type counter within the first 15 minutes of Sunday's session.

## Open questions

- **`TELEGRAM_GROUP_ID` value.** Confirmed the key is present at `.env.prod:153` and that `watchdog` uses `env_file: .env.prod`. Could **not** confirm the value is non-empty or points at the current supergroup `-1004419477368` rather than the retired `-1003872663727` — the classifier blocked the length/membership probe, and I did not attempt a workaround. This is the one thing standing between ea50030 being a no-op and the watchdog silently failing closed. One operator glance settles it.
- **ES rows in the LIVE `signals` table.** `es-draft.yaml` sets `emission_decision: shadow`, yet `booksmart_data.signals` holds `200726NY1` and `220726ASIA1` at `ESU6:CME`, while `staging_signals` holds **only** 32 GC rows. Both predate this range so it is not a regression here, but it directly contradicts e18b4de's stated premise that "staging_signals is where two of the three products actually live". Either the shadow path writes to the live table under some branch, or ES/NQ shadow signals are not landing at all — the second would mean the ES/NQ soak has no evidence accumulating.

## What I verified

- **Fuzz, `split_text`**: 400 cases at `max_chars=3900` with realistic tag/URL sizes — clean on termination, ≤ max_chars, per-part balance, and content preservation. 2,000 cases across `max_chars ∈ {20,40,90,200,3900}` — 1,244 non-terminating, 77 empty-content parts, 19 unbalanced/content-loss (all at `max_chars` smaller than a single tag, which is pre-existing behaviour of the mid-tag guard, not new).
- **Deterministic repro** of the hang at the production default, in a watchdog thread against the shipped function (not my instrumented copy).
- **Targeted tests, all green**: `test_telegram_rendering.py` + `test_telegram_formatters.py` (93 passed); `tests/ai/test_mech_evidence.py` (38 passed); `test_signals_product_scope.py` + `integration/test_nats_feed.py` + `test_recorder.py` + `test_monitoring.py` + `test_config_golden_snapshot.py` (195 passed).
- **`ruff check src/`**: All checks passed; B905 confirmed selected in `pyproject.toml:71-77`.
- **Live DB** (`booksmart-timescaledb-1`, read-only queries): instrument-value distribution across `signal_attempts` / `signals` / `staging_signals`, and the recent-session code inventory.
- **Static totality checks**: 26/26 `(specialist, STATE)` pairs mapped with no extras, `DEFER_STATE` fallback resolves for all 6 keys, sentences ASCII-only and HTML-safe.
- **Could not check**: MBP frame-shape behaviour under live tick load (market closed); the `TELEGRAM_GROUP_ID` value; whether the running images are built from 7b02584 (container created 16:04 UTC, after the last commit, but I did not verify the image digest against the tree).
