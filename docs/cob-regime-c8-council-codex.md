# Verdict: REJECT — blockers 1, majors 1, minors 3

## Findings

### B1. `window_seconds` is measured in process time, so replay speed and process stalls change the signal's market horizon

**Locations:** `src/booksmart/indicators/liquidity/dynamics.py:168-173, 205-224, 727-731`; `src/booksmart/indicators/liquidity/heatmap.py:201-211, 240-258`; `src/booksmart/feeds/simulator/replay_feed.py:22-31, 103-126`; `src/booksmart/core/types.py:79-106`.

`on_frame.timestamp` is not the host wall clock. The production caller takes it from `bbo.timestamp` at `heatmap.py:211`, and replay deliberately preserves recorded event timestamps while changing delivery speed. The new sixth scalar instead stores `time.monotonic()` and classifies the span of delivery/processing time.

**Concrete failure:** replaying one recorded sequence at 1x and 10x can publish different `window_seconds` and different `signal_horizon` values. A sparse recording whose book frames are all admitted by the 100 ms heatmap throttle still has its monotonic span divided by ten at 10x. At speed 0, the result becomes CPU-speed-dependent. A process pause has the opposite effect: it lengthens the apparent observation horizon even though no additional market observations occurred. At 1800 seconds, that operational delay is relabelled `STRUCTURAL`, which `SignalHorizon` documents as a 30-minute-plus observation rather than as slow ingestion. A container restart does not preserve either span; `reset_session()` clears the deque and returns to cold state, so monotonic provides no restart continuity.

The marker-window precedent at `dynamics.py:183-197` does not transfer. That clock schedules an operational flush. The regime field is persisted and presented as the effective observation horizon of the frames' market evidence. Replay/backtest output should not vary with the playback-speed knob.

**Change:** carry the supplied feed timestamp in `_RegimeScalar` and compute the first-to-last feed-time span for `window_seconds`; keep monotonic only for capture, check, and flush scheduling. On a timestamp regression (for example, a looping replay), reset the regime deque rather than silently mixing two epochs. Replace the clock arm with a replay-invariance arm: identical frames and feed timestamps delivered under two monotonic schedules must publish the same window and horizon.

### M1. The cold state publishes a measured-looking horizon when no measurement exists

**Locations:** `src/booksmart/indicators/liquidity/dynamics.py:127-145, 790-798, 823-833`; `src/booksmart/ai/context_engine.py:149-155, 634-643`; `src/booksmart/ai/specialists/runtime.py:620-658, 686-706`.

The nominal 1200-second configuration is not the effective observation horizon before the first successful evaluation. Nevertheless, construction and `reset_session()` make `get_summary()` publish `SESSION`. That whole dict is rendered into the liquidity specialist prompt and hashed into its cache. `regime="UNKNOWN"` and `coverage_complete=false` mitigate the error, but they do not make the confident horizon statement true.

**Concrete failure:** after startup or the reconnect reset at `main.py:5896-5917`, the specialist can receive `regime='UNKNOWN'` beside `signal_horizon='SESSION'` while the detector has zero qualifying frames. Seeding `0.0` would merely change the false statement to `TACTICAL`; nominal and zero are both sentinels disguised as observations.

**Change:** use `None` for the unmeasured state, reset to `None`, and emit `signal_horizon: None` until `_detect_regime` completes. Keep `LiquidityRegimeEvent.signal_horizon` required because an event is only constructed after an evaluation. Now that the council has selected the cold contract, add a public-seam assertion for `None`; N19 should no longer deliberately survive.

### m1. The deterministic window assertions allow a half-second error

**Location:** `tests/test_liquidity_indicator.py:1903-1908, 1985-2022`.

Both tests patch the complete clock sequence, and production rounds the span to two decimals, so there is no scheduler jitter to absorb. `pytest.approx(..., abs=0.5)` lets a systematic `+0.49`-second error survive. Its implicit relative tolerance is not currently the dominant tolerance (the expected values are 90 and 45), but it remains enabled and repeats the repo's known `approx` hazard.

**Concrete failure:** a bad offset applied before classification can pass the measurement arm yet flip an event placed within half a second of the 1800-second boundary.

**Change:** assert the exact published values here, or use `pytest.approx(expected, abs=0.005, rel=0)` to match the two-decimal contract.

### m2. The second constructor still encodes the stale 600-second/STRUCTURAL pair

**Locations:** `tests/test_indicator_persistence.py:161-173`; `src/booksmart/core/types.py:94-106, 746-769`.

The commit correctly removes the defaults and both in-repo constructors pass both fields. However, the persistence helper explicitly constructs `window_seconds=600.0` with `SignalHorizon.STRUCTURAL`, even though `classify_horizon(600.0)` is `SESSION`. This is the same stale pair the production comment says was removed.

**Concrete failure:** the persistence contract test blesses a state that the only production constructor cannot emit, so a later mapper or validation regression can be reasoned about from impossible fixture data.

**Change:** make the helper pair consistent (`SESSION` with 600 seconds, or `STRUCTURAL` with more than 1800 seconds) and update its expected row.

### m3. The plan-required market-dynamics ledger entry is absent

**Location:** `tasks/cob-regime-badge-2026-09-01.md:1392-1398`.

Section 10.5 explicitly requires C8 to add a ledger entry because the persisted column changes from nominal to measured semantics and the deploy boundary is part of that fact. Target commit `1f98ae63` changes only `core/types.py`, `dynamics.py`, and `test_liquidity_indicator.py`; it does not add the entry.

**Concrete failure:** after deployment, an analyst can split old nominal rows from new measured rows only if the deployment timestamp is recorded. Without the promised entry, the in-place semantic boundary is lost.

**Change:** add the C8 ledger entry before deployment, initially marking the deploy boundary pending, then fill the exact deployment timestamp when it occurs.

## Claims checked and refutations

| Claim | Result against `1f98ae63` |
|---|---|
| The stale defaults had the wrong nominal arithmetic. | **TRUE.** The shipped config is 12,000 frames at 100 ms, or 1200 seconds, and `classify_horizon(1200)` is `SESSION` (`config.py:19,81`; `core/types.py:94-106`). |
| Exactly two construction sites exist and both explicitly pass the pair. | **TRUE in-repo.** They are `dynamics.py:749-762` and `tests/test_indicator_persistence.py:161-173`. Whole-tree searches found no deserializer, `dataclasses.replace`, persistence read-back, `**kwargs` factory, or helper that reconstructs this event. Persistence is one-way through `core/models.py:926-939`. The test site's inconsistent values are finding m2, not an omitted argument. |
| The 1800-second flip reaches persistence. | **TRUE only on a regime transition.** The event computes the horizon at `dynamics.py:749-762`, and `core/models.py:926-939` writes both fields. A horizon crossing with an unchanged regime emits no event, so the crossing itself is not persisted; the next regime transition records the then-current value. |
| The flip reaches the liquidity specialist and its cache. | **TRUE.** `get_summary()` writes the string at `dynamics.py:823-833`; `heatmap.py:696-705` nests the whole dict; `context_engine.py:149-155` installs it as `heatmap_dynamics`; registry ownership at `registry.py:265-278` makes the whole value both digest substrate (`runtime.py:635-658`) and prompt text (`runtime.py:686-706`). A SESSION/STRUCTURAL change therefore invalidates the specialist cache. |
| The flip reaches the WebSocket serializer and frontend. | **FALSE.** The 10-second COB path reads the summary at `main.py:5601-5618`, but `serializers.py:834-842` selects only state, confidence, shift, basis, and since. `frontend/src/types/events.ts:773-782` and `frontend/src/types/guards.ts:365-373` contain no horizon or window. History read-back also omits both at `websocket/history_api.py:398-408`. |
| Recorded feed-age peaks prove that this monotonic span crosses 1800 seconds. | **FALSE.** The record describes an upstream sender queue making the entire feed run late (`tasks/feed-latency-2026-08-31.md:35-42`). Event age can reach 2791 seconds while arrivals remain continuous enough to fill every 100 ms capture slot. The new span crosses 1800 only when the retained host captures themselves cover more than 1800 seconds because of gaps, rejected captures, or suspension. Feed age and inter-capture span are different measurements. |
| Writing `_last_window_seconds` on every evaluation can pair it with a different label. | **FALSE.** `_detect_regime` snapshots one `frames` list at `dynamics.py:642-649`, computes the label and span from that snapshot, and performs no await or callback before the writes. On the no-transition arm, `new_regime == self._current_regime`; on the transition arm, the current label is immediately replaced. The hoist is correct. |
| The target contains unrequested production or frontend work. | **FALSE.** The target commit itself changes only the two specified production files and the liquidity test file. The red predecessor is not its direct parent; unrelated commits between `aaf78e0a` and `1f98ae63` are not part of the target commit. |

## Test-arm assessment

| Arm | Sensitivity and resilience |
|---|---|
| Published measured span (`:1903-1908`) | Behavior-facing through the emitted event and kills the nominal-window mutant. It is not a change detector. Its tolerance is unnecessarily loose (m1). |
| Summary/event horizon agreement (`:1910-1921`) | Behavior-facing and boundary-name-independent. It kills the hardcode while remaining resilient to renamed horizon buckets or moved thresholds. |
| Latest evaluation rather than transition (`:1923-1965`) | Kills the transition-latch mutant. The 45/95-second `classify_horizon(a) != classify_horizon(b)` guard is effective, so the horizon assertion cannot pass vacuously. |
| Reset to cold (`:1967-1983`) | Kills omission of the reset and deliberately stays resilient to the cold-value decision. That was appropriate before council review; after M1 is resolved, a separate arm must pin the selected `None` behavior. |
| Monotonic versus replay timestamps (`:1985-2022`) | The 45/32,400-second guard is effective and the arm is behavior-facing, not a structural mirror. It is sensitive and resilient, but it pins the wrong time-domain contract described in B1. |

The pre-existing tuple arrangements at `tests/test_liquidity_indicator.py:278-282, 571-613, 645-655, 1453-1469` retain their first five values and add only a steadily increasing sixth value. The benchmark and direct arrangements use the same 100 ms cadence as their config; the shared helper derives the cadence from `frame_interval_ms`. No pre-existing assertion reads the tuple or `signal_horizon`, so those edits do not change what the existing tests measure. They are legitimate private-state ARRANGEs, not change-detector assertions.

## Verification performed

- Confirmed the three reviewed files at the working-tree HEAD were byte-equivalent to `1f98ae63` before executing the focused test.
- `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src`, `python -m pytest -p no:cacheprovider tests/test_liquidity_indicator.py::TestRegimeWindowIsMeasuredNotNominal -q` -> **5 passed in 1.12s**.
- `git diff --check aaf78e0a 1f98ae63` produced no whitespace errors.
- The full suite and Ruff were not rerun by this review leg; the target commit message records the implementer's full gates, while this leg independently checked the changed behavior and immutable call graph.
