NEEDS-FIXES

All citations are against `9ef9ef74` unless explicitly marked `51e5f6ee`.

## Findings

### MAJOR — `window_seconds` causes recurring cache misses, not one miss after deployment

**Claim.** Normal frame-span growth changes the liquidity digest on every evaluation, refuting the claim that the shape change causes only one initial cache miss.

**Evidence.** `_last_window_seconds` is rewritten from the retained frame span on every evaluation (`src/booksmart/indicators/liquidity/dynamics.py:732-744`). `_own_payload` includes `heatmap_dynamics` whole, and `_state_digest` hashes its unfiltered representation (`src/booksmart/ai/specialists/runtime.py:620-658`). A changed digest bypasses the cache-hit branch and schedules another call (`src/booksmart/ai/specialists/runtime.py:404-437`). The cache is an in-memory instance dictionary only (`src/booksmart/ai/specialists/runtime.py:212-224`), so no persisted digest can be corrupted.

**Failure scenario.** With an otherwise constant RANGE book, consecutive evaluations published `window_seconds=45.0` and `50.0`. Another executed probe showed `digest_equal=False` for otherwise identical contexts at `90.0` and `95.0`. Two panel runs inside the 300-second refresh period therefore make two liquidity calls instead of reusing the first finding. This can recur throughout deque fill and whenever a saturated deque’s measured span changes.

**Specific change.** Add a digest-only projection that excludes exact `window_seconds` while leaving it in `_render_evolution_block`. Let `signal_horizon` invalidate at a category boundary and the existing TTL refresh the precise magnitude. Add tests proving `90→95` keeps the digest stable while SESSION→STRUCTURAL changes it. If exact-span invalidation is intentional, record and accept its recurring call cost and remove the one-miss claim.

**Verification.** Executed probes produced:

```text
frame_10_window=45.0
frame_11_window=50.0
digest_equal=False
```

### MAJOR — editing the skill last does not reliably activate it in the newly deployed process

**Claim.** Code-before-skill prevents an old-image/new-skill mismatch, but the running process can continue using the old cached prompt after the skill edit.

**Evidence.** `src/` is copied into the image (`Dockerfile:14-22`), while all three product services bind-mount `skills/` (`docker-compose.yml:80-84`, `docker-compose.yml:146-150`, `docker-compose.yml:247-251`). `load_specialist_prompt` is unbounded-`lru_cache`d and uses a singleton `PromptBuilder` that also caches (`src/booksmart/ai/specialists/registry.py:43-58`, `src/booksmart/ai/specialists/registry.py:68-84`). The startup model probe does not load specialist text; the first panel loads it later (`src/booksmart/ai/specialists/runtime.py:226-260`, `src/booksmart/ai/specialists/runtime.py:404-429`).

**Failure scenario.** Deploy `9ef9ef74`, let one liquidity panel run, then edit `skills/specialists/liquidity.md`. The mounted file changes, but the live process returns the cached old prompt and hashes the old prompt version. The model continues receiving the new regime fields without their new doctrine. Reversing the order is also unsafe: a watchdog restart on the old image can load doctrine naming absent fields, while the current prompt says missing fields mean the event did not occur (`skills/specialists/liquidity.md:383-396`).

**Specific change.** Use this complete order:

1. Deploy the image containing `9ef9ef74`.
2. Edit the skill.
3. Recreate all three product services on that image.
4. Verify the in-process prompt version changed.

A single-restart alternative must stop the old services before editing the skill and start only the new image afterward.

**Verification.** Source and compose inspection. I did not mutate or restart live containers.

### MAJOR — all four new tests survive an ISO value sourced from the wrong timestamp

**Claim.** The tests pass when `regime_since_iso` uses the latest frame rather than the regime transition, allowing the model’s dwell to disagree with the wire and remain stale after reset.

**Evidence.** `on_frame` updates `_last_frame_timestamp` on every frame (`src/booksmart/indicators/liquidity/dynamics.py:156-176`), while `_regime_since` changes only inside the label-transition branch (`src/booksmart/indicators/liquidity/dynamics.py:740-745`). Reset clears `_regime_since` but not `_last_frame_timestamp` (`src/booksmart/indicators/liquidity/dynamics.py:779-805`). The ISO tests inject private regime state and call `_detect_regime` directly, leaving `_last_frame_timestamp=None` in their arrange (`tests/test_liquidity_indicator.py:1687-1716`). F1-F3 cover representation and absence, while F4-F6 cover the window (`tasks/cob-regime-followups-2026-09-02.md:351-367`).

**Failure scenario.** I applied this in-memory mutant:

```python
source = self._last_frame_timestamp or self._regime_since
regime_since_iso = source.isoformat() if source else None
```

All four new arms passed. Driving the public frame path then produced:

```text
epoch_iso=2026-09-03T23:52:39.089815+00:00
mutant_iso=2026-09-03T23:52:44.089815+00:00
after_reset_iso=2026-09-03T23:52:44.089815+00:00
```

The wire reports the correct transition while the model sees a five-second-younger regime and then a stale time after reset.

**Specific change.** Add a public-path arm that drives `on_frame`, parses `regime_since_iso`, and asserts it denotes the same instant as `regime_since`. Reset that same object and assert the ISO becomes `None`. Add the wrong-source mutant above to section 6.

**Verification.** Executed in-memory mutant: `4 passed`. No file was edited.

### MAJOR — item 2 does not yet pin the complete regime field set

**Claim.** Referring only to the predecessor’s shift/basis table leaves the new companion pairs and the raw epoch outside the proposed prompt contract’s explicit scope.

**Evidence.** Item 2 names only which branches publish signed `avg` versus unsigned `max` (`tasks/cob-regime-followups-2026-09-02.md:107-120`). The actual regime subset has eight fields: `regime`, `regime_confidence`, `regime_shift_ticks`, `regime_shift_basis`, `regime_since`, `regime_since_iso`, `signal_horizon`, and `window_seconds` (`src/booksmart/indicators/liquidity/dynamics.py:830-850`). The runtime renders the nested dictionary verbatim (`src/booksmart/ai/specialists/runtime.py:620-633`, `src/booksmart/ai/specialists/runtime.py:686-706`). C4 already exposed its three additions through this same route (`src/booksmart/indicators/liquidity/dynamics.py:810-823` at `51e5f6ee`; `src/booksmart/ai/specialists/runtime.py:620-706` at `51e5f6ee`).

**Failure scenario.** A model receives an UPTREND containing an `avg` shift, raw epoch, ISO time, SESSION label, and 90-second window. A prompt addition containing only the branch table explains the shift but still leaves the model free to prefer the raw epoch or treat SESSION as a magnitude rather than a category derived from 90 seconds.

**Specific change.** Pin the non-prose scope as those eight fields. The contract must establish:

- `regime_since` and `regime_since_iso` describe the same transition; ISO is for model reasoning and epoch remains for the wire.
- `signal_horizon` is classified from measured `window_seconds`.
- The branch table determines shift basis and sign.

Do not add `previous_regime`, `sample_count`, or `window_fill_pct`; those belong to `LiquidityRegimeEvent`, not this summary (`src/booksmart/core/types.py:746-769`). The operator still owns the wording.

**Verification.** Compared the C4 and `9ef9ef74` summary shapes with the runtime renderer.

### MINOR — the 95.6% result is conditional and can contain hidden cross-reset undercounts

**Claim.** The measurement describes retained unsaturated transition pairs, not all GC tape, because faster cycles leave the sample sooner and the stored rows cannot identify every cross-reset pair.

**Evidence.** The query keeps consecutive transition rows only when `sample_count` increases, remains below 12,000, and the gap is 20–3,600 seconds (`tasks/cob-regime-followups-2026-09-02.md:47-73`; `docs/market-dynamics-ledger.md:668-673`). The ledger acknowledges that 77.8% of GCZ6 rows are saturated and the rate sample is the unsaturated minority (`docs/market-dynamics-ledger.md:694-712`). Reconnect handling resets the heatmap marker (`src/booksmart/main.py:5896-5925`), which clears `_regime_frames` (`src/booksmart/indicators/liquidity/dynamics.py:779-805`). Persisted rows contain no boot/reset generation (`src/booksmart/core/models.py:353-368`).

**Failure scenario.** A row has `sample_count=3000`; a reconnect resets the deque; 500 seconds later the next transition has `sample_count=4000` after 4,000 new frames. The pair passes the stated filters and reports `(4000-3000)/500 = 2 fps`, although the post-reset rate was `4000/500 = 8 fps`. It therefore implies STRUCTURAL when the actual full-deque span would be SESSION.

High-rate cycles also spend less time unsaturated, biasing this sampling mechanism toward slower periods. Conditioning on regime transitions can pull the other way, so the net magnitude cannot be recovered from the aggregates.

**Specific change.** Re-run from a monotone appended-frame counter segmented by a persisted process/reset generation, or use per-row measured `window_seconds` after enough post-C8 rows exist. Until then, describe 95.6% as applying to retained unsaturated transition pairs, not the full tape.

This does not reverse item 5: an observed span remains the truthful classifier input, whereas the nominal span remains an unobserved expression.

**Verification.** Source-verified. I could not settle the net bias empirically because the raw rows, SQL, and reset identities are not present in the repository.

### MINOR — the ISO arm pins one lexical spelling rather than the timestamp instant

**Claim.** Comparing directly with `t0.isoformat()` rejects an equivalent `Z` rendering that preserves the same aware ISO-8601 instant.

**Evidence.** The implementation and test use the same formatter (`src/booksmart/indicators/liquidity/dynamics.py:839-844`; `tests/test_liquidity_indicator.py:1695-1703`). The consumer is an LLM-visible representation, not a parser requiring the `+00:00` spelling (`src/booksmart/ai/specialists/runtime.py:700-706`).

**Failure scenario.** Changing `2026-09-02T12:00:00+00:00` to `2026-09-02T12:00:00Z` preserves the instant and offset awareness but fails the arm.

**Specific change.** Parse the observed ISO string, assert it is aware, and compare its instant with `regime_since` or `t0`. F1’s float mutant remains killed because a float cannot be parsed as an ISO string.

**Verification.** Source-verified. A rename or extraction does not affect the assertions, but equivalent lexical normalization does.

## A–E dispositions

**A — settled, with the recurring-cache finding above.** The COB wire is unchanged: the serializer selects named fields and maps only `regime_since` to `since` (`src/booksmart/websocket/serializers.py:791-843`). The full dictionary enters `ContextEngine` (`src/booksmart/ai/context_engine.py:149-155`) and then the specialist render/digest. Other consumers select named subfields and ignore additions (`src/booksmart/ai/prompt_builder.py:1540-1548`; `src/booksmart/ai/mech_dimensions.py:594-604`; `src/booksmart/signals/bias_tracker.py:676-689`; `src/booksmart/signals/trigger.py:223-245`).

Attempt auditing stores the context as schema-free gzipped JSON in `LargeBinary` (`src/booksmart/signals/attempts.py:72-85`; `src/booksmart/core/booksmart_data_models.py:98-122`). `liquidity_regimes` is fed by the separate event contract (`src/booksmart/core/types.py:746-769`; `src/booksmart/core/models.py:926-939`). I found no schema, validator, golden fixture, TypeScript interface, database column set, or set-equality assertion pinning the complete summary key set. The digest is not persisted.

**B — settled.** Every built-in BBO source is timezone-aware:

- NATS constructs UTC timestamps (`src/booksmart/feeds/nats_feed.py:1240-1244`, `src/booksmart/feeds/nats_feed.py:1273-1286`).
- Synthetic uses `datetime.now(timezone.utc)` (`src/booksmart/feeds/simulator/synthetic_feed.py:120-136`).
- Replay attaches UTC to naive recordings (`src/booksmart/feeds/simulator/replay_feed.py:193-204`).
- The direct Rithmic handler constructs UTC timestamps (`src/booksmart/feeds/rithmic/mbo_handler.py:59-76`, `src/booksmart/feeds/rithmic/mbo_handler.py:149-176`).

The heatmap takes `bbo.timestamp` and forwards it unchanged (`src/booksmart/indicators/liquidity/heatmap.py:198-212`, `src/booksmart/indicators/liquidity/heatmap.py:240-259`). Historical bars and the trade seeder do not reach this path.

Replay preserves explicit non-UTC offsets, so “always UTC” is too strong, but those values remain aware and unambiguous (`tests/integration/test_replay.py:306-326`). The five replay timezone tests passed. I found no current naive ingress; awareness is not enforced at `on_frame`, so this conclusion covers current call sites rather than future/custom feeds.

**C — settled as insufficient on sensitivity and mostly sound on resilience.** F1-F6 represent useful defects, and F4 correctly asserts the magnitude rather than only the bucket (`tasks/cob-regime-followups-2026-09-02.md:356-372`). They are insufficient because the wrong-source mutant survives.

The 6(a) helper drives public `on_frame` with deterministic feed and monotonic clocks, firing one transition at the nineteenth frame; exact `90.0` is therefore sound (`tests/test_liquidity_indicator.py:1882-1936`, `tests/test_liquidity_indicator.py:2074-2089`). Python equality does not distinguish `90` from `90.0`, but JSON has no relevant integer/float distinction. The assertions otherwise target returned/event behavior rather than private storage. The private ISO arrange and lexical ISO comparison are the resilience qualifications above.

**D — decision settled; population percentage not settled.** The sample censoring and hidden-reset possibility prevent settling the all-tape bias magnitude. They do not support the nominal alternative. The implementation measures the span at every evaluation and classifies that same value (`src/booksmart/indicators/liquidity/dynamics.py:732-738`, `src/booksmart/indicators/liquidity/dynamics.py:756-769`, `src/booksmart/indicators/liquidity/dynamics.py:845-850`). Keep measured classification and narrow the empirical claim pending a population-valid measurement.

**E — settled as incomplete without the final recreate.** Code-before-skill is the correct direction. Skill-before-code exposes any newly started old-image process to fields its producer cannot emit. The complete safe sequence is code deployment, skill edit, and controlled recreation. The proper field set is the eight-field regime subset identified above.

## Commands executed

- `git diff --name-status 9ef9ef74..HEAD -- src tests frontend skills` returned no executable-surface drift.
- The four new arms passed baseline. The initial no-autoload run passed the two synchronous arms but lacked async support; rerunning the async arms with `pytest_asyncio.plugin` produced `2 passed`.
- `TestReplayTimestampsAreAware` produced `5 passed`.
- The in-memory wrong-source mutant produced `4 passed`, then demonstrated the ISO/epoch disagreement and stale reset value.
- Cache probes demonstrated `45.0→50.0` span growth and `digest_equal=False` for `90.0→95.0`.