> **Capture note, written by the caller and not by the reviewer. Everything below the rule is leg B's
> own output, verbatim and unedited.** This leg ran in a read-only sandbox and so could write no
> file of its own; its stdout was captured and copied here, which is why saving it is a step in the
> caller's log rather than something the agent did for itself.
>
> - **Invocation:** `codex exec --model gpt-5.6-sol -c model_reasoning_effort=xhigh --sandbox
>   read-only -`, prompt on stdin, flags as separate ARGV tokens. The banner confirmed
>   `model: gpt-5.6-sol` and `reasoning effort: xhigh` rather than silently falling back to a
>   default, which is how this leg fails quietly.
> - **Council:** launched in the same message as leg A (`opus-reviewer`, Opus 5 at max,
>   `docs/cob-predeploy-council-opus.md`), so neither leg could see the other's findings.
> - **Not adjudicated here.** This file is the artifact. The dispositions are elsewhere.

---

# COB regime chip batch (D490) — pre-deploy adversarial review, leg B

Reviewed `54f6092e684ffae1802883e02b4d649da5246e47..deef20db114a6885f7f5b07b2de7c6b065326d43`.

The existing Graphify graph was used only to locate candidate paths. Every claim below was revalidated against `deef20db` with `git show`, source search, or an executed probe.

## BLOCKER 1 — Active depth is timestamped with the cached BBO clock, so the model can receive a current regime with a zero or understated window and dwell

**Claim:** MBO and MBP updates discard their own timestamps and stamp every captured depth frame with the last BBO timestamp; therefore a changing book with an unchanged BBO can publish `UPTREND`, `regime_window_seconds=0.0`, `regime_dwell_seconds=0.0`, and `signal_horizon=TACTICAL`.

**Verification:** Executed and confirmed by reading.

Evidence at `deef20db`:

```text
src/booksmart/main.py:6487-6504
6487: elif isinstance(event, OrderBookEvent):
6488:     order_book.process_mbo_event(event)
6493:     heatmap.on_book_update(order_book)
...
6496: elif isinstance(event, OrderBookSnapshot):
6499:     order_book.replace_mbp_levels(
6504:     heatmap.on_book_update(order_book)
```

Both event types carry independent feed timestamps:

```text
src/booksmart/core/types.py:149-184
149: class OrderBookEvent:
153:     timestamp: datetime
...
174: class OrderBookSnapshot:
183:     timestamp: datetime
```

But the heatmap discards them:

```text
src/booksmart/indicators/liquidity/heatmap.py:206-211,240-257
206: bbo = order_book.get_bbo()
...
210: depth = order_book.get_depth(n_levels=self.config.depth_levels)
211: timestamp = bbo.timestamp
...
240: bid_bins, ask_bins = self._clusterer.add_frame(..., timestamp)
...
256: self._marker.on_frame(
257:     bid_levels, ask_levels, mid_price, timestamp,
```

`OrderBook.update_bbo()` is the only path that changes this cached timestamp:

```text
src/booksmart/feeds/rithmic/order_book.py:180-190
180: def update_bbo(self, bbo_event) -> None:
...
185:     self._bbo = BBO(
...
190:         timestamp=bbo_event.timestamp,
```

The new values are then calculated directly from these stamps:

```text
src/booksmart/indicators/liquidity/dynamics.py:735-738,830-840
735: _, _, _, _, _, first_ts = frames[0]
736: _, _, _, _, _, last_ts = frames[-1]
737: window_seconds = round(last_ts - first_ts, 2)
...
836: elapsed = (self._last_frame_timestamp - self._regime_since).total_seconds()
840: return round(elapsed, 1) if elapsed >= 0 else None
```

An inline `LiquidityHeatmap` probe drove 20 active frames with two distinct depth shapes while holding only the cached BBO timestamp constant:

```text
active_depth_frames=20
distinct_depth_shapes=2
constant_cached_bbo_timestamp= 2026-09-04T12:00:00+00:00
regime=UPTREND
regime_shift_ticks=5.0
regime_window_seconds=0.0
signal_horizon=TACTICAL
regime_dwell_seconds=0.0
```

This also refutes `docs/cob-followups-council.md:53-54`, which concluded that dwell freezes only when the feed goes dark. Depth can be active while the BBO clock is stationary.

The current tests bypass this adapter. For example, `tests/test_liquidity_indicator.py:1994-2003` supplies advancing timestamps directly to `LiquidityMarker.on_frame()`, so it cannot detect the production clock substitution.

**Failure scenario:** Best bid and ask remain unchanged while deeper orders migrate. The detector updates its label and shift from live depth but measures every frame at the same old BBO instant. The liquidity specialist receives the zero-window result as current evidence and can treat a long-running book migration as a brand-new tactical regime.

**Smallest fix:** Pass `OrderBookEvent.timestamp` and `OrderBookSnapshot.timestamp` into `LiquidityHeatmap.on_book_update()` and use that timestamp for `DepthFrame` and `LiquidityMarker`; retain the BBO only for bid, ask, and mid. Add a seam test with a stationary BBO stamp and advancing depth-event stamps.

After that fix, mutate the selected timestamp at `heatmap.py:211` back to `bbo.timestamp`. I predict the present direct-to-`LiquidityMarker` window tests would survive; the new adapter-level test must kill it.

---

## BLOCKER 2 — The two-move deployment cannot activate the new prompt coherently and exposes the model to unexplained fields

**Claim:** Recreating the image before editing the skill starts the new producer against the old prompt, while editing the skill afterward does not update processes that have already cached it; the stated two-step deployment therefore has both a mismatch window and no deterministic activation step.

**Verification:** Cache behavior executed; deployment consequences reasoned from the mounted paths and call chain.

The new summary is rendered wholesale:

```text
src/booksmart/ai/context_engine.py:151-154
151: heatmap_data = await self.liquidity_heatmap.get_heatmap_summary(instrument)
154: context["heatmap_dynamics"] = heatmap_data.get("dynamics", {})
```

```text
src/booksmart/ai/specialists/runtime.py:700-706
700: ts = ctx.get("timestamp") or ""
701: payload = SpecialistRuntime._own_payload(key, ctx)
...
703: body = "".join(
704:     f'<field name="{field}">{value!r}</field>' for field, value in payload.items()
705: )
```

The current skill describes `heatmap_dynamics` only as active stacking versus pulling:

```text
skills/specialists/liquidity.md:383-396
383: PAYLOAD REALITY — WHAT YOUR EVOLUTION BLOCK DELIVERS
...
385: `heatmap_targets` ... `heatmap_dynamics` (active stacking vs pulling),
...
394: A field that is empty/missing for a given cycle ...
395: means that event has NOT occurred
```

The prompt is cached in process memory:

```text
src/booksmart/ai/specialists/registry.py:68-84
68: @lru_cache(maxsize=None)
69: def load_specialist_prompt(key: str) -> str:
...
84:     return _prompts()._load_skill(f"specialists/{key}")
```

Executed cache probe:

```text
first_call= old prompt
second_call_after_source_would_change= old prompt
underlying_reads= 1
cache= CacheInfo(hits=1, misses=1, maxsize=None, currsize=1)
```

The batch plan itself already records the omitted activation operation:

```text
tasks/cob-regime-followups-2026-09-02.md:293-296
293: A final container recreate is required, and a restart is not enough.
294: ai/specialists/registry.py:68 is @lru_cache(maxsize=None) ...
295: a live process holds the old prompt text for its whole life.
```

The need for another process start is correct. The assertion that a restart is insufficient is not: the cache is process-local, so restarting the Python process clears it; recreating the container is a stronger but unnecessary form of the same activation.

There is a second deployment dependency: the frontend is not shipped by a Docker image rebuild. The supported deployment script builds `frontend/dist.next`, swaps it into the live mount, and recreates caddy:

```text
scripts/deploy.ps1:506-511
506: # Build the SPA into dist.next before touching containers.
509: Build-Spa
511: docker compose ... build
```

```text
scripts/deploy.ps1:581-591
581: # ... atomically swap the freshly-built SPA onto the live dist
583: Swap-SpaDist
585: docker compose ... up -d
591: Recreate-Caddy
```

**Failure scenario:** Immediately after step 1, the model sees `regime_shift_ticks` and `regime_shift_basis` without the basis doctrine and may treat an unsigned `"max"` value as directional. After step 2, processes that already loaded the skill continue indefinitely on the old prompt. Watchdog restarts can then create a mixed fleet in which some products use the new prose and others do not.

**Smallest fix:** Make the deployment an explicit coordinated activation:

1. Build the image and stage the SPA without activating them.
2. Quiesce the three signal processes.
3. Edit the mounted skill.
4. Activate the image/SPA and start or recreate all three processes.

If the mismatch interval is explicitly accepted, the minimum remains a third operation after the skill edit: restart or recreate all three product processes. Step 1 must use `scripts/deploy.ps1` or otherwise include its SPA build/swap/caddy operations.

Rollback must still restore the skill before restoring the old image.

---

## MAJOR 1 — The replay rewind guard misses exact loop boundaries and preserves stale derived regime state even when it fires

**Claim:** `ReplayFeed(loop=True)` has no explicit loop-boundary reset; the timestamp heuristic uses strict `<` and clears only `_regime_frames`, so short recordings can straddle loops and longer recordings retain the previous loop’s label, shift, confidence, window, and horizon during warm-up.

**Verification:** Executed and confirmed by reading.

```text
src/booksmart/feeds/simulator/replay_feed.py:81-86,128-132
81: async def stream(...):
82:     while self._connected:
...
86:         with open(self.file_path, "r") as f:
...
128:     if not self.loop:
129:         break
132:     logger.info("ReplayFeed loop %d complete, restarting...", ...)
```

```text
src/booksmart/indicators/liquidity/dynamics.py:168-175
168: feed_ts = timestamp.timestamp()
169: if self._regime_frames and feed_ts < self._regime_frames[0][5]:
...
173:     self._regime_frames.clear()
174: self._regime_frames.append(...)
```

The regression test uses an artificially earlier second start and waits for an entire second pass before asserting:

```text
tests/test_liquidity_indicator.py:2320-2332
2320: cfg, dyn, emitted, start = self._drive_constant_skew(...)
2321: second_start = start - timedelta(days=1)
...
2325: for i in range(frames):
...
2332: assert dyn.get_summary()["signal_horizon"] == classify_horizon(span).value
```

Executed probe:

```text
equality_before= {'regime': 'UPTREND', 'regime_window_seconds': 95.0,
                  'signal_horizon': 'SESSION', 'regime_dwell_seconds': 25.0}
loop_restart_equals_oldest= True
equality_after_one_restart_frame= {'regime': 'UPTREND',
                                   'regime_window_seconds': -5.0,
                                   'signal_horizon': 'TACTICAL',
                                   'regime_dwell_seconds': None}

strict_rewind_before= {'regime': 'UPTREND', 'regime_shift_ticks': 5.0,
                       'regime_shift_basis': 'avg',
                       'regime_window_seconds': 95.0,
                       'signal_horizon': 'SESSION',
                       'regime_dwell_seconds': 25.0}
strict_rewind_retained_frames= 1
strict_rewind_after_one_frame= {'regime': 'UPTREND',
                                'regime_shift_ticks': 5.0,
                                'regime_shift_basis': 'avg',
                                'regime_window_seconds': 95.0,
                                'signal_horizon': 'SESSION',
                                'regime_dwell_seconds': None}
```

**Failure scenario:** A recording shorter than the deque restarts exactly at the retained oldest timestamp. The strict comparison does not reset it, yielding a negative measured window that `classify_horizon()` labels `TACTICAL`. When the rewind is strictly earlier, the deque clears but the model continues receiving the previous loop’s `UPTREND +5t / SESSION` until the new sample reaches the evaluation floor.

**Smallest fix:** Expose an explicit replay-loop boundary and invoke the existing full market/heatmap session reset before yielding the next loop’s first event. Do not change `<` to `<=` as the primary fix; legitimate duplicate timestamps would then cause false resets.

Add two public-seam tests:

- A recording whose first replayed timestamp exactly equals the retained oldest timestamp.
- The summary immediately after the first frame of a new pass, before warm-up completes.

For the second test, replace the full reset with the current deque-only clear. I predict the existing test survives because it asserts only after the complete second pass; the new immediate-state test must fail.

---

## MAJOR 2 — The proposed model prose and dashboard tooltip falsely equate a signed average with both sides moving in that direction

**Claim:** Positive `"avg"` means the average of the two side shifts is positive; only UPTREND/DOWNTREND guarantee both sides agree, while TRANSITIONAL can publish a positive average with one side moving down.

**Verification:** Executed and confirmed by reading.

The draft says:

```text
tasks/cob-regime-followups-2026-09-02.md:322-326
322: regime_shift_ticks IS ONLY SIGNED WHEN regime_shift_basis IS "avg".
...
324: Under "avg" it is the two sides averaged and
325: THE SIGN IS THE DIRECTION: positive is both sides shifted up against the mid
```

The classification only requires the average for TRANSITIONAL:

```text
src/booksmart/indicators/liquidity/dynamics.py:697-715
697: elif bid_shift > trend_shift and ask_shift > trend_shift:
698:     new_regime = "UPTREND"
...
709: elif avg_shift > trend_shift / 2:
710:     new_regime = "TRANSITIONAL"
...
713: elif avg_shift < -trend_shift / 2:
714:     new_regime = "TRANSITIONAL"
```

The dashboard tooltip repeats the same overstatement:

```text
frontend/src/features/flow/modules/CobModule.tsx:31-33,61-67
33: const BASIS_SUBJECT ... = { avg: 'both sides', max: 'the larger side' };
...
65: `${subject}${of} moved its volume-weighted centre of mass by this many `
```

A default-threshold probe used valid price levels whose volume-weighted bid centre moved down half a tick while the ask centre moved up four:

```text
configured_thresholds= {'trend': 3.0, 'breakout': 5.0}
actual_side_shifts_ticks= {'bid': -0.5, 'ask': 4.0}
public_summary= {'regime': 'TRANSITIONAL', 'regime_confidence': 0.35,
                 'regime_shift_ticks': 1.75, 'regime_shift_basis': 'avg'}
```

**Failure scenario:** The specialist receives `TRANSITIONAL +1.75 / avg` and is explicitly taught that both sides moved upward, although the bid side moved downward. It can convert an opposed or asymmetric book into false bilateral bullish corroboration.

**Smallest fix:** State that the sign is the direction of the two-side average. Say separately that UPTREND and DOWNTREND guarantee agreement between sides; TRANSITIONAL does not. Change the tooltip to describe “the average of the two side shifts,” not that both sides moved by the displayed amount.

---

## MAJOR 3 — The draft’s confidence-to-shift invariant is false for opposed-shift RANGE

**Claim:** The fallback RANGE branch publishes `max_shift` but assigns a fixed `0.4` confidence, contradicting the proposed statement that every label’s confidence is computed from the statistic beside it.

**Verification:** Executed and confirmed by reading.

```text
tasks/cob-regime-followups-2026-09-02.md:329-332
329: WHICH LABEL PUBLISHES WHICH BASIS IS FIXED
...
331: Each label's confidence is computed from the same statistic published beside it,
332: so the number and the confidence can never disagree.
```

```text
src/booksmart/indicators/liquidity/dynamics.py:693-720
693: if max_shift < range_max:
...
695:     confidence = max(0.3, 1.0 - max_shift / ...)
696:     shift_ticks, shift_basis = max_shift, "max"
...
717: else:
718:     new_regime = "RANGE"
719:     confidence = 0.4
720:     shift_ticks, shift_basis = max_shift, "max"
```

Executed outputs from two opposed-shift RANGE cases:

```text
opposed_range_3= {'regime': 'RANGE', 'regime_confidence': 0.4,
                  'regime_shift_ticks': 3.0, 'regime_shift_basis': 'max'}
opposed_range_4= {'regime': 'RANGE', 'regime_confidence': 0.4,
                  'regime_shift_ticks': 4.0, 'regime_shift_basis': 'max'}
```

**Failure scenario:** The model is told that confidence is a calibrated transformation of the adjacent magnitude, but two materially different maximum shifts carry the same fixed confidence. It can infer a relationship the producer does not implement.

**Smallest fix:** Remove the invariant from the prose or disclose the opposed-shift RANGE exception. Changing the confidence formula is a separate trading-behavior decision and is not required merely to make the draft accurate.

---

## MINOR 1 — The draft gives the wrong cold-state contract for `regime_confidence`

**Claim:** `regime_confidence` is `0.0` before evaluation and after reset, outside the draft’s stated `0.1 to 1.0` range, while `regime` and confidence use value sentinels rather than absence.

**Verification:** Executed and confirmed by reading.

```text
tasks/cob-regime-followups-2026-09-02.md:318-320,350-351
318: The same payload carries ...
319: regime_confidence (0.1 to 1.0),
...
350: Any of these absent for a cycle means NOT YET COMPUTED
```

```text
src/booksmart/indicators/liquidity/dynamics.py:130-135
130: self._current_regime: str = "UNKNOWN"
131: self._regime_confidence: float = 0.0
133: self._regime_shift_ticks: float | None = None
134: self._regime_shift_basis: str | None = None
```

Executed cold summary:

```text
cold= {'regime': 'UNKNOWN', 'regime_confidence': 0.0,
       'regime_shift_ticks': None, 'regime_shift_basis': None}
```

**Failure scenario:** During warm-up, the model sees `UNKNOWN / 0.0`, not absent fields, and the proposed range provides no interpretation for that ordinary state.

**Smallest fix:** Document `0.0` as the cold/reset confidence sentinel and enumerate nullability per field rather than applying one absence rule to the entire list.

---

## MINOR 2 — Two added confidence assertions are D497 change detectors

**Claim:** The batch’s same-label confidence test asserts `_regime_confidence` directly even though `get_summary()` is the public/model-observed seam.

**Verification:** Executed with the repository’s own hygiene checker; resilience conclusion reasoned by reading.

```text
tests/test_liquidity_indicator.py:1355-1367
1355: assert self._get_regime(dyn) == "UPTREND"
1356: assert dyn._regime_confidence == pytest.approx(0.7)
...
1365: assert self._get_regime(dyn) == "UPTREND"
1366: assert dyn._regime_confidence == pytest.approx(1.0)
1367: assert dyn.get_summary()["regime_confidence"] == pytest.approx(1.0)
```

Command:

```text
python scripts/test_hygiene.py --range 54f6092e..deef20db
```

Output:

```text
test_hygiene: refusing the commit.
test_hygiene: tests/test_liquidity_indicator.py:1356:
  an assert reads private state `._regime_confidence`
test_hygiene: tests/test_liquidity_indicator.py:1366:
  an assert reads private state `._regime_confidence`

Private state may arrange, never assert.
```

The test is sensitive, but not resilient. The behavior-preserving prefactor I would apply is to move the backing value from `self._regime_confidence` at `dynamics.py:131,728` into a private regime-state object while keeping `get_summary()["regime_confidence"]` unchanged. I predict lines 1356 and 1366 fail with an attribute error despite no observable behavior change.

**Smallest fix:** Assert the two values through `dyn.get_summary()["regime_confidence"]`. No production change is required.

## Verification and limits

Executed successfully:

```text
python -m ruff check --no-cache src scripts tests
All checks passed!
```

```text
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest \
  tests/test_liquidity_indicator.py tests/websocket/test_new_events.py \
  -q -s -p pytest_asyncio.plugin -p no:cacheprovider

155 passed, 1 warning in 7.62s
```

```text
npx tsc -p tsconfig.app.json --noEmit --tsBuildInfoFile NUL
exit 0
```

```text
git diff --check 54f6092e..deef20db -- <scoped paths>
exit 0
```

The exact full pytest command could not start because the read-only sandbox provides no writable temporary directory:

```text
FileNotFoundError: [Errno 2] No usable temporary directory found
```

Vitest likewise reached no tests because its workers attempted to create a directory under `%TEMP%`:

```text
Test Files (193)
Tests no tests
Errors 193 errors
Error: EPERM: operation not permitted, mkdir '...\Temp\...\web'
```

Docker state could not be independently inspected:

```text
permission denied while trying to connect to the docker API
at npipe:////./pipe/docker_engine
```

Therefore, current deployment state is taken from the operator’s premise and the repository’s recorded measurement, not independently re-measured here. The scoped diff contains no migration, environment, or configuration file. The WebSocket additions degrade mixed old/new browser pairs to a label-only chip rather than causing a parse failure.

No mutation was applied because this leg is read-only. No file was created or edited.

**VERDICT: REJECT — deploying unchanged risks feeding the trading model live-looking zero or negative regime windows from the wrong clock, leaving the new field semantics unexplained or inconsistently cached across product processes, and carrying stale regimes across replay loops.**
