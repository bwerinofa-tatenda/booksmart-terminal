# Brief model switch to DeepSeek V4.1 Flash, 2026-09-23

## CONTRACT

**FROZEN:** 2026-09-23

Go in words, 2026-09-23: "cool these seems like minor changes, lets apply these quick fixes /
continue", on items 1 and 2 of `docs/narrative-flash-replay-2026-09-23.md` "What the switch to Flash
has to carry".

Deliverables:

1. `_deepseek_reasoning_effort` returns the configured effort for `deepseek-flash`, so the brief
   call runs at the `high` effort the replay measured. Red test first, then the fix.
2. `AI_BRIEF_MODEL=deepseek-flash` in `.env.prod`, live in the three product containers.

Checks that decide done:

- `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
  pass, output shown.
- Mutating the fix back makes the new test fail.
- Inside `booksmart`, `booksmart-es` and `booksmart-nq`: `load_ai_config().brief_model` is
  `deepseek-flash`, and `_deepseek_reasoning_effort('high', 'deepseek-flash')` is `high`.

Anti-goals: no change to `AI_NARRATIVE_ENABLED`, the narrative system prompt, the wall guidance,
`max_tokens`, or the fallback list. Item 3 (`max_tokens` headroom) is not in this go.

## STATUS

- **STATUS:** done. Both deliverables are live and every contract check passes.
- **LAST UPDATED:** 2026-09-23T08:31Z
- **DONE:**
  - `301faa5a` red test: 2 failed, 25 passed, the `deepseek-flash` request body carrying no
    `reasoning_effort`.
  - `12d05717` green fix: 27 passed.
  - Mutation, 2026-09-23: dropping the `deepseek-flash` clause fails the two new tests (2 failed,
    25 passed); widening to `startswith("deepseek-")` fails the four non-v4 tests (4 failed, 23
    passed). Both restored with `git checkout`, fix confirmed at `providers.py:149`.
  - `ruff check --no-cache src scripts tests`: all checks passed.
  - Full suite at `12d05717`: 8,276 passed, 1 skipped, 26 deselected, exit 0, 275 s.
  - Records: D596 row `be3b42f7`; operator ruling and a lesson `24139d04`.
  - `.env.prod:83` (live since the 08:24Z recreate) set to `AI_BRIEF_MODEL=deepseek-flash` at
    2026-09-23T08:11:50Z (the file's `LastWriteTimeUtc`; the 08:22Z first written here was typed
    by hand and wrong) by an anchored `sed -i`. Counts only: 219 lines before and after, one key
    line, `^AI_BRIEF_MODEL=deepseek-flash$` matches once, and a Python byte count reads 219 LF and
    0 CR, so line endings are unchanged. It fires on the next create of `booksmart`,
    `booksmart-es` and `booksmart-nq` and moves every LLM brief to `deepseek-flash`. It stays inert
    on `watchdog` and `rithmic-bridge`, which read no brief setting.
  - Deploy gates, 2026-09-23T08:20Z: a rebuild ships 8 commits since the image of
    2026-09-22T11:36:47Z, and none of them changes live behaviour except `12d05717` and D586's
    `bb43882d` (the narrative flag is off). `3136d050`'s compose band is already live in GC
    (`RITHMIC_STRIKE_BAND_DOLLARS=120` inside the container), so the recreate keeps it. No dirty or
    untracked file in any image path, the bridge, or the SPA source. The three dirty tracked files
    are peers' docs, so `-Force` is used, as in `tasks/deploy-2026-09-22.md`. DNS: all five hosts
    OK. Memory: 1,884 MB free physical, 27.9 of 39.3 GB committed.
  - Review `de1e46ae`, `docs/brief-flash-switch-review-2026-09-23.md`: no blocker, no major.
    Three minors, F1 to F3, all fixed in `fca48004` (28 passed). The two mutants the reviewer found
    surviving are now killed: M3 (`"flash" in model` at `providers.py:149`) fails
    `test_non_v4_models_never_send_effort[deepseek-flash-lite]`, and M4 (aliasing the model to
    `deepseek-v4-flash` in the request body at `:463`) fails
    `test_body_sends_reasoning_effort_for_v41_flash` on the model assert. Both 1 failed, 27 passed,
    both restored with `git checkout`, and the diff is empty.
  - Deploy gates re-run 2026-09-23T08:21Z: a rebuild now ships 9 commits, the extra four being the
    peer session's edge scripts and their tests (`55a0962f`, `57c8da76`, `cff3d527`, `f2afe831`),
    none of which runs in the product. Image paths clean, no bridge commit since the image, so the
    800 MB floor applies: 893 MB, then 1,290 MB. DNS five of five OK. `up -d --dry-run` on the
    caddy overlay reports `timescaledb` and `nats` as `Running`, so neither is recreated.
  - Deploy attempt 1, 08:22:28Z: exit 1 at `deploy.ps1`'s first precondition, `CADDY_DOMAIN` unset
    in the shell. Nothing built or recreated. The live edge carries `CADDY_DOMAIN=localhost`.
  - Deploy attempt 2, from `86344f57` with `$env:CADDY_DOMAIN='localhost'`: exit 0 at
    08:26:59Z, deployed `86344f57-dirty`. Preflight, SPA build, infra, migration (at head), health
    (5 containers) and caddy edge gates all passed. Image created 08:24:13Z. `rithmic-bridge`,
    `watchdog`, the three products and caddy were recreated; `timescaledb` and `nats` were not.
  - Contract check, 08:27Z: in `booksmart`, `booksmart-es` and `booksmart-nq`,
    `load_ai_config()` gives `'deepseek-flash' high`, and `_deepseek_reasoning_effort` returns
    `high` for both the configured pair and `('high', 'deepseek-flash')`. RestartCount 0 on all
    four recreated app containers.
  - One live `DeepSeekProvider.generate` call from the GC container, `deepseek-flash` at `high`,
    `max_tokens` 256: served as `deepseek-flash`, text `READY`, 16 completion tokens.
  - Logs after the recreate: zero error, critical or traceback lines in the three products. The
    bridge logged one `rithmic.live_bar_connection_error` (history plant busy during the startup
    reseed) at 08:25:27Z, logged in again at 08:25:38Z with 3 subscriptions acked, and reset its
    backoff as stable at 08:26:38Z. Heartbeat RTT 249 ms.
  - Live tape: 4 minute bars each for ESZ6, GCZ6 and NQZ6 from 08:25Z to 08:28Z at 08:30Z, all
    written within 3 minutes of their minute.
  - GC orphan census, dry, 120 s, spot 4358.75 (GC's own `Subscribing to GC options` line at
    08:25:07Z), band 120: 696 symbols, **0 out-of-band**, so no send. The recreate replaced the
    bridge, so no old process's subscriptions survived (D592 is moot here), which is below the 21
    `tasks/feed-lag-2026-09-22.md` left at 05:01Z.
- **NEXT:** none. Item 3 (`max_tokens` headroom) stays gated on the wall guidance, per D596.
- **DECIDED:**
  - I implement the one-line fix directly rather than through an opencode leg: the brief would be
    longer than the change, as with D586.
  - Review need check: needed, because the change reaches the running system. Scope is
    `providers.py` `_deepseek_reasoning_effort`, its caller in `DeepSeekProvider.generate`, and the
    test file. One `opus-code-reviewer` pass, before the deploy.
  - I apply the review fixes directly too, for the same reason as the fix: three test lines and two
    docstrings.
  - The `.env.prod` write is a staged deploy. It fires on the recreate `scripts/deploy.ps1` does,
    and moves every LLM brief (narrative, market, daily, weekly) to `deepseek-flash`. It stays
    staged on `watchdog` and `rithmic-bridge`, which read no brief setting.
  - The fallback list stays as it is. After three `deepseek-flash` attempts the chain tries the two
    Nemotron OpenRouter entries, then `deepseek-v4-pro`, `deepseek-v4-flash` and `deepseek-chat`.
- **OPEN:** none.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| Production drops the effort for `deepseek-flash` | mechanism | `providers.py:149`, `startswith("deepseek-v4-")` | 2026-09-23 |
| `deepseek-flash` accepts `reasoning_effort` `high` | measured | replay `results.json`: 50 of 50 Flash calls sent `high`, served as `deepseek-flash`, zero `"error"` keys | 2026-09-23 |
| Production brief effort is `high` | measured | `load_ai_config().brief_reasoning_effort` in all three product containers | 2026-09-23T08:07Z |
| No compose file pins an `AI_BRIEF_*` key | measured | Grep `AI_BRIEF\|AI_NARRATIVE` over `*.yml`: no match | 2026-09-23 |
| `.env.prod` has LF line endings, so `sed -i` keeps them | measured | `grep -c $'\r' .env.prod` returned 0 | 2026-09-23 |
| Nothing is staged in `.env.prod` today | measured | file written 2026-09-22T11:41:02Z, every product container started later | 2026-09-23T08:05Z |
| The brief chain falls back to Pro after Flash | mechanism | `orchestrator.py` `_build_attempt_chain`, `PROVIDER_ALT_MODELS["deepseek"]` | 2026-09-23 |
