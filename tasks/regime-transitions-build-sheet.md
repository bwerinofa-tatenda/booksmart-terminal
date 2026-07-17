# Build sheet — Plan 2/4 (signal redesign): regime ladder live + transition detector + conjunction-gated Watching/flip

**Status:** LOCKED (planned 2026-07-13, Fable max; evidence verified same day against branch `symbol-agnostic`)
**Revision:** 2026-07-14 — hardening pass (Fable max): verbatim current-code anchors inlined at wiring sites; all locked values unchanged. Review chain: Opus 4.8 max adversarial review (4 majors, 3 minors — all fixed by GPT-5.6-sol application pass, verified), independent GPT-5.6-sol second review pending.
**Anchor protocol:** every "Current code (verbatim)" block below must match the file byte-exactly (whitespace included). Line numbers are orientation only — LOCATE BY MATCHING THE QUOTED TEXT. If a quoted block is not found exactly once in the named file, STOP-ON-GAP: report the file + section, do not improvise.
**Planner:** Fable 5 (design authority — every table/value below is decided; do not redesign)
**Intended implementer:** Opus 4.8 xhigh. Execute literally, STOP-ON-GAP: if a cite doesn't match, a shape differs, or an instruction is ambiguous, STOP and report — do not improvise.
**Scope:** 4 commits (A–D). New detector `src/booksmart/signals/regime_transitions.py`; `RegimeTransition` event; `regime_transitions` table; Watching advisories to the SIGNALS thread; activation of Plan 1's reserved `TRANSITION_ALIGN` score row. NO auto-signals from transitions (operator ruling: flip-influence, never signal-emission). NO trigger-grammar additions (deferred to Plan 3). NO prompt/skills changes. NO cadence changes to briefs/signals.
**Series:** Plan 2 of 4 per memory `signal-redesign-exploration`. Commit D REQUIRES Plan 1 (tasks/emission-gates-score-build-sheet.md) Commits A+B merged — STOP-ON-GAP if `src/booksmart/signals/emission.py` does not exist.
**Rollout ruling (2026-07-15, operator):** ALL FIVE envs go live together AT RELAUNCH in `.env.prod` — `AI_PRICE_REGIME_ENABLED=true`, `AI_VOL_REGIME_ENABLED=true`, `BARS_LOOKBACK_HOURS=25` (co-requisite; `.env` currently ships 16), `AI_REGIME_TRANSITION_ENABLED=true` — the D.4 one-session stagger between prompt exposure and detector is WAIVED. The D.6 July-8 replay review happens pre-relaunch and remains the flip precondition. Committed defaults stay dark (D.5/.env.example gates unchanged).
**Empirical basis (GC study 2026-07-13, docs/regime-onset-study-guide.md):** naked drift onsets are noise (hit 43–51%, 63–83% flap within 3 min); escalation scales monotonically with vol regime (30m: QUIET 9.7% → ELEVATED 34.3% → EXPANDED 46.2%); trend confirmations at 5m/15m are late/exhaustion. Hence: 3-minute confirmation, vol≥ELEVATED conjunction, no 5m monitoring, ESCALATION advisories only at 30m/1h.
**Test invocation (always):** `PYTHONPATH=src python -m pytest` (bare pytest imports the wrong sibling repo). Gate on zero NET-NEW failures vs `tasks/baseline-tests.txt`.

---

## 0. Established facts (verified 2026-07-13 — re-read cites before editing)

- Classifiers exist and are pure: `classify_price_regime(returns_points, window_name)` `src/booksmart/indicators/delta/price_regime.py:39` → BALANCED / DRIFT_UP / DRIFT_DOWN / TRENDING_UP / TRENDING_DOWN (None input → None); thresholds dict `PRICE_REGIME_THRESHOLDS` price_regime.py:26-36 (5m/10m/15m: drift 10 trend 20; 30m/1h: 20/30; 4h: 30/45; 8h: 30/55; 12h: 40/70; 24h: 60/105). `classify_vol_regime(range_points, window_name)` `src/booksmart/indicators/delta/vol_regime.py:38` → QUIET / ELEVATED / EXPANDED; thresholds vol_regime.py:25-35 (5m/10m/15m: 15/28; 30m/1h: 30/45; 4h: 55/70). Per-product override via template YAML: `_price_regime` strict parser templates.py:280 (exact key set {drift,trend}, fail-at-load), `_vol_regime` :298; `configure_price_regime`/`configure_vol_regime` templates.py:371/387 overwrite the module dicts in place (applied at templates.py:478-479).
- Regime is DARK and prompt-only today: `price_regime_enabled: bool = False` config.py:298 (env `AI_PRICE_REGIME_ENABLED`), `vol_regime_enabled: bool = False` config.py:304 (env `AI_VOL_REGIME_ENABLED`), both wired into `DeltaTracker` at main.py:1514-1519, consumed ONLY by `get_state` (tracker.py:398-404 → `_compute_state(..., include_price_regime=..., include_vol_regime=...)` tracker.py:261; labels attached per-TF at tracker.py:320/:333). `_emit_delta_update` (tracker.py:377-396) calls `_compute_state` with defaults False → `DeltaUpdate` events are regime-free. No regime event, no regime column, no regime trigger TYPE exists anywhere. Prompt lines render at prompt_builder.py:1104-1131 only when labels present. Config comments: flipping the flags requires `BARS_LOOKBACK_HOURS=25`.
- Delta rows per TF carry `returns_points` (may be None, tracker.py:302-311), `window_fill_pct` (tracker.py:313), `window_seconds` (:314); snapshot uses one `now_epoch = int(time.time())` (tracker.py:283). NO per-row age field.
- Proven transition-machinery precedent (the structural template for this whole sheet): SVI axis — hysteresis machine `_advance_regime_machine` svi/tracker.py:310 (pending regime must hold k consecutive bucket closes; confirmed at :375), event `SVIAlert` core/types.py:636-659 (fields instrument, timestamp, flow_regime, previous_regime, message, ..., 120s non-escalating cooldown per docstring :638-648), persistence via main.py closure `_persist_svi_alert` subscribed at main.py:1108, bias-trigger TYPE `SVI_REGIME` bias_tracker.py:472-474.
- EventBus core/event_bus.py:20 — `subscribe(event_type, handler)` :41, `publish(event)` :60, EXACT-type dispatch :62-63 (no subclass matching). Subscription blocks in main.py: persistence ~:1106-1129, handlers ~:3923-3951.
- Background-loop house pattern: `delta_snapshot_loop` main.py:4243 (sleep 30, calls `delta.get_state(active_symbol)` :4260); six similar loops main.py:4100-4280; all created at main.py:5060-5069. Hot loop has a 1s idle tick that no-ops (main.py:4951-4952) — NOT used by this sheet.
- Market-hours gate used by the signal loop: `active_market_hours.is_open(now)` main.py:4379.
- SVI flow read is async: `async def SVITracker.get_current_state(instrument)` `src/booksmart/indicators/svi/tracker.py:539` → dict with `"flow_regime"` (:588); confirmed labels ∈ {WARMING_UP, TRENDING_LONG, TRENDING_SHORT, DRIFT_LONG, DRIFT_SHORT, ABSORBING, CHOPPY, NEUTRAL} (svi/tracker.py:24-33).
- Standing directive snapshot accessor is **raw**, not freshness-gated: `AIOrchestrator.get_live_specialist_bias()` returns `self._live_specialist_bias` directly (`src/booksmart/ai/orchestrator.py:564-565`; called at main.py:4382). Freshness is a separate check in `_live_specialist_bias_is_current(snapshot, now)` (`src/booksmart/main.py:253-276`): valid parsed/non-malformed brief, current GC session, and age ≤ 4500s (75 min). The detector binding must apply that helper in a main.py wrapper before exposing the snapshot; snapshot carries `parsed_brief` (ParsedBrief: bias, alternatives[Alt.bias], ...).
- Telegram: briefs thread via `broadcast_brief_alert` bot.py:645 → `briefs_thread_id` (:69/:98); signals thread via `broadcast_signal` bot.py:569 → `signals_thread_id` (:59/:88). Armed-setup advisory precedent: `format_armed_setup_advisory` formatters.py:1118 (HTML TelegramMessage, header "ARMED SETUP — WATCHING {direction}"), drained one-shot at main.py:4428-4437.
- Persistence house pattern for event streams: model in core files + main.py subscriber closure (e.g. `_persist_liquidity_regime` main.py:1000 subscribed :1119). Plan-1 tables (`signal_attempts.decision_json` etc.) live in booksmart_data_models.py; tests get schema free via `bd_session` create_all (tests/conftest.py:36-56).
- Plan 1 integration point: `EmissionInputs`/`decide_emission` in `src/booksmart/signals/emission.py` with reserved input `aligned_onset_direction: str | None = None` and component row `TRANSITION_ALIGN`; Plan 1 leaves the input None and computes the row as 0.0 (Plan 1 sheet §§A.1/1.3).
- Hard deferrals (never do): no PRICE_REGIME/VOL_REGIME trigger TYPE in bias_tracker (Plan 3); no off-slot brief/signal triggering (Plan 3 owns cadence); no refactor of BiasStatusTracker or SVI machinery; no 5m/10m monitoring; no changes to `_emit_delta_update`.

---

## 1. Locked design (implementer makes ZERO decisions here)

### 1.1 Detector state machine

New class `RegimeTransitionDetector` in NEW FILE `src/booksmart/signals/regime_transitions.py`. Constructed with injected reads only: `ladder_getter: Callable[[], dict]` (sync), `svi_getter: Callable[[], Awaitable[dict | None]]` (**async**), `snapshot_getter: Callable[[], Any | None]` (sync; returns a freshness-checked snapshot or None), plus `event_bus`, `instrument: str`, and config values (§1.6). `evaluate_minute` is async and must `await svi_getter()`; the detector never receives or imports `DeltaTracker`/`SVITracker` objects. It is evaluated once per closed minute by a new loop (§ Commit B). No LLM, no DB, no Telegram inside the detector — it only publishes events.

**Monitored (window, axis) set — exactly these windows/axes, a module constant, not config:**

| axis | windows | confirmed label domain |
|---|---|---|
| PRICE | 15m, 30m, 1h | BALANCED, DRIFT_UP, DRIFT_DOWN, TRENDING_UP, TRENDING_DOWN |
| VOL | 30m, 1h | QUIET, ELEVATED, EXPANDED |

The table whitelists only axes/windows; it is **not an edge whitelist**. Every confirmed previous→new label change within a monitored axis/window updates detector state and produces a `RegimeTransition` with a total `kind`. This includes fast BALANCED→TRENDING breakouts, direct QUIET↔EXPANDED vol changes, same-rank direction flips, and cross-rank direction flips. The §1.7 send matrix alone decides which persisted events become advisories; no confirmed change is dropped because its edge was not listed as an advisory example.

5m/10m are deliberately absent (flap rates 63–83%); 4h+ deliberately absent (too slow to act on intraday; 4h context remains prompt-side).

**Per-minute evaluation:** call a NEW method `DeltaTracker.get_regime_ladder(instrument)` (§ Commit B) which returns per-window `{price_regime, vol_regime, returns_points, range_points, window_fill_pct}` computed with BOTH include-flags forced True — the detector must see regimes even while the prompt flags stay dark. For each monitored window, the hard NO-READ predicate is exactly `price_regime is None OR vol_regime is None`; when true, neither axis advances or resets its streak and `last_no_read` is recorded. Otherwise feed each axis label into its pending-transition streak. `window_fill_pct` is trade-bucket time coverage/warmth (`src/booksmart/indicators/delta/tracker.py:64-104`), not bar-return/range availability (those providers determine label computability at `tracker.py:292-333`): never use `window_fill_pct < 0.6` as a hard gate. Low fill still seeds/advances/confirms normally and remains copied onto each event for observability, including the 18–36 minute 30m/1h delta-coverage rebuild after `FeedReconnected`.

- current confirmed label L; fresh label F.
- F == L → clear pending.
- F != L: if pending.label == F → pending.streak += 1; else pending = (label F, streak 1).
- pending.streak >= K (K = `regime_transition_confirm_minutes`, default 3) → CONFIRMED transition L→F: publish event (subject to cooldown §1.3), set confirmed label = F, clear pending.

This duplicates the ~20-line streak kernel pattern of `_TokenState`/`_advance` (bias_tracker.py:798-813/:969-995) and `_advance_regime_machine` (svi/tracker.py:310) INSIDE the detector — deliberately self-contained; do NOT refactor or import from those live modules.

**Startup / gaps:** on first evaluation (or after ≥ `2*K` consecutive NO-READ minutes) the detector SEEDS confirmed labels from the fresh read without emitting events (no transition on boot). Market-closed minutes (loop gates on `active_market_hours.is_open`) do not advance streaks.

### 1.2 Event (exact shape)

`@dataclass class RegimeTransition` in `src/booksmart/core/types.py`, modeled on SVIAlert. **The template — current code (verbatim, core/types.py:636-660):**

```python
@dataclass
class SVIAlert:
    """Emitted when the CONFIRMED flow regime transitions.

    The tracker runs a confirmation machine: a pending regime must hold for k
    consecutive bucket closes (k smaller when it escalates rank) before the
    confirmed regime changes and an alert fires. ``signal_horizon`` is the
    confirmed regime's age at confirmation time
    (``classify_horizon(regime_age_seconds)``), so a long-held regime alerts as
    STRUCTURAL; a freshly confirmed one as TACTICAL/SESSION. A 120 s cooldown is
    a backstop that suppresses only non-escalating alerts (state always
    updates, so ``previous_regime`` is always truthful). ``window_seconds`` is
    the long-window span and no longer drives the horizon.
    """

    instrument: str
    timestamp: datetime
    flow_regime: str
    previous_regime: str
    signed_pressure_short: float
    persistence_lag1: float
    message: str
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 0.0
    regime_age_seconds: float = 0.0
```

The new dataclass (place adjacent to SVIAlert):

```python
instrument: str
timestamp: datetime            # loop wall clock (UTC) at confirmation
axis: str                      # "PRICE" | "VOL"
window: str                    # "15m" | "30m" | "1h"
previous_label: str
new_label: str
magnitude: float | None        # returns_points (PRICE) or range_points (VOL) at confirmation
vol_regime: str | None         # same-window vol label at confirmation (PRICE events; None for VOL)
window_fill_pct: float | None
confirmed_minutes: int         # K actually used
kind: str                      # "ONSET" | "REVERSAL" | "ESCALATION" | "FADE" | "FLAP_RESOLVE" | "VOL_SHIFT"
direction: str | None          # ONSET/REVERSAL only: NEW label UP→LONG, DOWN→SHORT; else None
conjunction: dict | None       # §1.4 record, PRICE ONSET/REVERSAL events only
message: str                   # one-line human summary
```

`kind` is a **total function** over every distinct ordered pair in the PRICE label domain (20 pairs; intensity BALANCED=0, DRIFT=1, TRENDING=2; direction comes from `_UP`/`_DOWN`):

| previous→new PRICE relation | kind |
|---|---|
| new is BALANCED, previous is DRIFT_* | `FLAP_RESOLVE` |
| new is BALANCED, previous is TRENDING_* | `FADE` |
| BALANCED→DRIFT_* or BALANCED→TRENDING_* | `ONSET` |
| same direction DRIFT_x→TRENDING_x | `ESCALATION` |
| same direction TRENDING_x→DRIFT_x | `FADE` |
| previous is directional and new is the opposite direction, at either intensity (all eight ordered opposite-direction pairs) | `REVERSAL` |

Every VOL label change is `VOL_SHIFT`. No confirmed distinct-label pair may return `None`. The event `kind` enum is therefore `ONSET | REVERSAL | ESCALATION | FADE | FLAP_RESOLVE | VOL_SHIFT`. For `ONSET` and `REVERSAL`, `direction` is derived from the **new** label (`*_UP`→`LONG`, `*_DOWN`→`SHORT`); other kinds carry `direction=None`.

### 1.3 Cooldown

Per (axis, window, previous_label→new_label) key: after publishing, suppress an identical re-publication for `regime_transition_cooldown_seconds` (default 600). ESCALATION and QUIET→ELEVATED/ELEVATED→EXPANDED events are EXEMPT (always publish — they are strictly-more-information, mirroring SVI's non-escalating-only cooldown). Suppressed confirmations still update the confirmed label (state moves; only the event is muted).

### 1.4 Conjunction gate (PRICE `kind in {ONSET, REVERSAL}` only) — the study-derived actionability filter

Computed at confirmation time, recorded verbatim into `event.conjunction`:

Compute this record only for PRICE `ONSET` and `REVERSAL`, using the new label direction for both. `ESCALATION`, `FADE`, `FLAP_RESOLVE`, and `VOL_SHIFT` carry `conjunction=None`.

| check | predicate | source |
|---|---|---|
| C1_VOL | same-window vol label ∈ {ELEVATED, EXPANDED} | get_regime_ladder row |
| C3_FLOW | NEW label direction is UP and SVI `flow_regime` ∈ {TRENDING_LONG, DRIFT_LONG}; NEW direction DOWN mirrors {TRENDING_SHORT, DRIFT_SHORT}. `await svi_getter()` returning None or a dict with a missing/unknown `flow_regime` = fail (defensive read; never subscript a coroutine) | `await svi_getter()`; real method is async at `src/booksmart/indicators/svi/tracker.py:539`, key at :588 |
| C4_BRIEF | the main.py freshness wrapper returned a non-None snapshot AND (`parsed_brief.bias == NEW-label direction` OR any `Alt.bias == NEW-label direction`); direction mapping `*_UP`→LONG, `*_DOWN`→SHORT. “Fresh” means `_live_specialist_bias_is_current(snapshot, datetime.now(timezone.utc))` passed; the raw orchestrator accessor alone is insufficient | sync `snapshot_getter()` wrapper; raw accessor `src/booksmart/ai/orchestrator.py:564-565`, freshness helper `src/booksmart/main.py:253-276` |

`conjunction = {"C1_VOL": bool, "C3_FLOW": bool, "C4_BRIEF": bool, "grade": ...}` with grade:

- `"ALIGNED"` — C1 AND C3 AND C4 → Watching advisory (ACTIONABLE framing) + arms TRANSITION_ALIGN (§1.5) for ONSET or REVERSAL
- `"WATCH"` — C1 AND (exactly one of C3, C4) → Watching advisory (attention framing), no arm
- `"MUTE"` — NOT C1, or (C1 and neither C3 nor C4) → event persisted only, NO advisory

(There is no C2 — the 3-minute confirmation IS the survival check, already passed by construction.)

### 1.5 TRANSITION_ALIGN activation (Plan 1 reserved row goes live — Commit D)

Orchestrator gains `self._recent_regime_onsets: list[RegimeTransition]` maintained by the existing single main.py `on_regime_transition` handler calling a small setter `orchestrator.note_regime_transition(evt)`—never by a second EventBus subscription (§C.3). The historical list name covers both kinds: keep only PRICE events with `kind in {ONSET, REVERSAL}` and grade ALIGNED; prune entries older than `regime_transition_align_decay_minutes`, default 30. REVERSAL arms on the **new** label direction. At Plan 1's choke-point adapter, set the reserved `EmissionInputs.aligned_onset_direction` field to the most-recent unexpired qualifying event's direction, or None when no qualifying event remains, then compute:

```
TRANSITION_ALIGN = +1.0  if aligned_onset_direction == sig_type
                  -1.0  if aligned_onset_direction == opposite(sig_type)
                   0.0  otherwise (None, including no event or expiry)
# ONSET and REVERSAL both qualify; if both directions remain, the most recent event wins
```

This is a SCORE component (±1.0) — deliberately small: per the operator ruling a transition is "a bias flip with strong influence", not an auto-signal; and per the study naked onsets carry no standalone edge. The ±1.0 rides on top of E1/E3 which carry the real evidence weight.

### 1.6 Config surface (exact)

`AIConfig` (config.py, env-driven, house pattern of :298/:304):

| field | default | env |
|---|---|---|
| `regime_transition_enabled: bool` | `False` (DARK at merge) | `AI_REGIME_TRANSITION_ENABLED` |
| `regime_transition_confirm_minutes: int` | `3` | `AI_REGIME_TRANSITION_CONFIRM_MINUTES` |
| `regime_transition_cooldown_seconds: int` | `600` | `AI_REGIME_TRANSITION_COOLDOWN_SECONDS` |
| `regime_watch_max_per_hour: int` | `4` | `AI_REGIME_WATCH_MAX_PER_HOUR` |
| `regime_transition_align_decay_minutes: int` | `30` | `AI_REGIME_TRANSITION_ALIGN_DECAY_MINUTES` |

Weights, monitored axis/window set, and the total kind map are code constants (design values from the study; changing them is a planning act, not a knob). Per-product regime THRESHOLDS continue to come from the existing template mechanism (§0) — nothing new needed; ES/NQ get correct rungs when their CDF calibration lands (their sheet-blocking dependency, per docs/regime-onset-study-guide.md).

### 1.7 Watching advisory (SIGNALS thread — operator instruction 2026-07-13)

- NEW bot method `broadcast_signal_advisory(text: str | TelegramMessage)` in bot.py — 3-line mirror of `broadcast_brief_alert` (bot.py:645) targeting `self.signals_thread_id`. Signals into the signals thread stay untouched (`broadcast_signal` unchanged).
- NEW formatter `format_regime_watch_advisory(evt_payload: dict) -> TelegramMessage` in formatters.py, modeled on `src/booksmart/telegram/formatters.py:1118`. It must cover every kind admitted by the send matrix and branch exactly as follows:

**ONSET / REVERSAL** (`conjunction` present): use the shared HTML layout below. Header word is `REGIME WATCH` for ONSET and `REGIME REVERSAL` for REVERSAL. Direction is always derived from the new label (`*_UP`→`LONG side`, `*_DOWN`→`SHORT side`), so BALANCED→TRENDING fast onsets and every reversal render correctly. Import `PRICE_REGIME_THRESHOLDS` from `booksmart.indicators.delta.price_regime` and use `PRICE_REGIME_THRESHOLDS[window]["drift"]` for the exact `vs {drift rung} rung` value (constant/source values at `src/booksmart/indicators/delta/price_regime.py:26-36`). Render the C1/C3/C4 booleans as ✓/✗:

```
⚡ {kind == ONSET ? "REGIME WATCH" : "REGIME REVERSAL"} — {new_label *_UP→"LONG side"|*_DOWN→"SHORT side"} ({window})
NOT A SIGNAL — {ALIGNED: "conditions aligned; watching for a setup" | WATCH: "attention: displacement starting"}
Price: {previous_label} → {new_label} ({magnitude:+.1f} pts vs {drift rung} rung)
Vol: {vol_regime} {✓|✗}   Flow: {flow_regime} {✓|✗}   Brief: {bias or alt} {✓|✗}
Held {confirmed_minutes} min before confirming.
```

**ESCALATION** (`conjunction=None`): one line exactly `TREND CONFIRMED ({window}) {direction} — late-entry caution`, with direction derived from `new_label`. **VOL_SHIFT** (`conjunction=None`): one line exactly `VOL EXPANDED ({window}) — expect displacement`; only ELEVATED→EXPANDED reaches the formatter.

- Rate limits (in the main.py handler, not the formatter): ONSET/REVERSAL/ESCALATION key = `(window, direction)` and permits at most 1 advisory per 30 min; VOL_SHIFT key = `(axis, window, new_label)` (directionless). The global cap is `regime_watch_max_per_hour` per rolling hour. ONSET and REVERSAL send only for grade ALIGNED/WATCH; ESCALATION sends only at 30m/1h; VOL_SHIFT sends only ELEVATED→EXPANDED. FADE and FLAP_RESOLVE never pass the send matrix and therefore never enter the formatter in Plan 2 (lifecycle consumers arrive in Plan 3).

### 1.8 Persistence (exact)

`BdRegimeTransitionModel` → table `regime_transitions` in booksmart_data_models.py (house style of BdSignalModel `src/booksmart/core/booksmart_data_models.py:50-75`, schema `booksmart_data`): `id` BigInt Identity PK; `created_at` DateTime(tz) not null; `instrument` Text not null; `axis` Text not null; `window` Text not null; `previous_label` Text not null; `new_label` Text not null; `kind` Text not null (one of `ONSET | REVERSAL | ESCALATION | FADE | FLAP_RESOLVE | VOL_SHIFT`, always populated by the total map); `magnitude` Float nullable; `vol_regime` Text nullable; `window_fill_pct` Float nullable; `confirmed_minutes` Integer not null; `grade` Text nullable; `conjunction_json` Text nullable; `advisory_sent` Boolean not null default false. Indexes on `created_at`, `kind`. Event `direction` and `message` are intentionally not columns; direction is reconstructible from `new_label` where needed. Persistence closures are add-only (`batch_writer.add`, `src/booksmart/main.py:1000-1104`; `_persist_svi_alert` at :1037-1040), so the single `on_regime_transition` handler in §C.3 owns both the send decision and INSERT; there is no row-update path and no separate persistence subscriber. Transitions ARE the regime history — no periodic state snapshots (reconstructable; minute_bars + thresholds cover offline needs).

---

## COMMIT A — detector + event + unit tests

**Message:** `signals: regime-transition detector (streak-confirmed, conjunction-graded), no wiring`

### A.1 `src/booksmart/core/types.py` — add `RegimeTransition` dataclass exactly per §1.2, placed adjacent to SVIAlert (types.py:636 region).

### A.2 NEW FILE `src/booksmart/signals/regime_transitions.py` — `RegimeTransitionDetector` per §1.1/§1.3/§1.4. Public surface: `__init__(...)` per §1.1; `async evaluate_minute(now: datetime) -> list[RegimeTransition]` (returns published events; publishes via event_bus itself); internal state dicts keyed (axis, window). All external reads are constructor-injected callables: sync `ladder_getter: Callable[[], dict]`, async `svi_getter: Callable[[], Awaitable[dict | None]]`, sync `snapshot_getter: Callable[[], Any | None]`. `evaluate_minute` awaits the SVI getter and defensively treats None/missing `flow_regime` as C3 failure. Do NOT import DeltaTracker or SVITracker — this keeps the module pure/testable. Commit B binds the callables to the real tracker/accessor methods. Copy §1.1–§1.4 tables into the module docstring.

### A.3 NEW FILE `tests/signals/test_regime_transitions.py` — table-driven with a sync fake ladder callable, an **async** fake SVI callable, a sync fake snapshot callable, and a recording EventBus stub (local fakes, house style):
1. onset confirms only after K=3 consecutive minutes (2-minute flap → no event; label reverts → pending cleared);
2. NO-READ minutes (`price_regime is None OR vol_regime is None`) freeze both axis streaks (neither advance nor reset); `window_fill_pct=0.4` with both labels present does **not** freeze, can confirm, and the event retains 0.4 for observability;
3. boot seeding emits nothing;
4. cooldown mutes an identical repeat inside 600s but the confirmed label still moves; ESCALATION exempt;
5. conjunction grading: all 8 combinations of C1/C3/C4 → expected grade per §1.4 table;
6. BALANCED→TRENDING_UP and BALANCED→TRENDING_DOWN are ONSET and compute conjunction;
7. DRIFT_UP→DRIFT_DOWN is REVERSAL with new direction SHORT; TRENDING_UP→TRENDING_DOWN is REVERSAL; mirror-direction cases likewise;
8. PRICE kind totality: iterate all 20 distinct ordered pairs in the five-label domain and assert no pair returns None;
9. direction mapping uses the new label: `*_UP`→LONG / `*_DOWN`→SHORT for ONSET/REVERSAL in C3/C4;
10. VOL axis events (including direct QUIET↔EXPANDED) carry kind VOL_SHIFT, vol_regime=None, direction=None, and conjunction=None.

### A.4 Commit A gate
```bash
PYTHONPATH=src python -m pytest tests/signals/test_regime_transitions.py -q         # fully green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_a2.txt  # capture only; terminal prints nothing
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_a2.txt                       # MUST print nothing
grep -n "from booksmart.indicators" src/booksmart/signals/regime_transitions.py     # MUST print nothing (injection purity)
grep -n "REVERSAL" src/booksmart/signals/regime_transitions.py                     # MUST match the total PRICE kind map
grep -n "window_fill_pct < 0.6" src/booksmart/signals/regime_transitions.py         # MUST print nothing (fill is observability-only)
```
**STOP-IF (Commit A):** any §1.4 grading vector requires changing the table to pass; or any distinct ordered PRICE pair returns `None` instead of one of the six kinds.

---

## COMMIT B — ladder accessor + loop + persistence

**Message:** `regime transitions: minute loop, event persistence, DeltaTracker.get_regime_ladder`

### B.1 `src/booksmart/indicators/delta/tracker.py` — add public `get_regime_ladder(instrument)` adjacent to `get_state`: calls `_compute_state(instrument, include_price_regime=True, include_vol_regime=True)` and returns ONLY `{window: {"price_regime", "vol_regime", "returns_points", "range_points", "window_fill_pct"}}` for the monitored windows (15m/30m/1h). It must NOT read `self._price_regime_enabled` — always-on for the detector while prompts stay dark. (`range_points` per row is CONFIRMED present — set at tracker.py:332 under `include_vol_regime=True`; review verified 2026-07-13.)

**Current code (verbatim, tracker.py:398-404) — the method to sit beside; note how get_state passes the STORED flags where the new method forces True:**

```python
    def get_state(self, instrument: str) -> dict:
        """Get current state across all timeframes for context engine."""
        state = self._compute_state(
            instrument,
            include_price_regime=self._price_regime_enabled,
            include_vol_regime=self._vol_regime_enabled,
        )
```

### B.2 `src/booksmart/main.py`:
- Construct the detector **only** in the loop/task-creation region immediately before `src/booksmart/main.py:5060-5069`, where every dependency is in scope. Do not construct it beside `DeltaTracker` (`main.py:1514-1519`): `orchestrator` is not created until `main.py:2134`, so that earlier site would raise NameError while binding the snapshot wrapper. Bind `ladder_getter=lambda: delta.get_regime_ladder(active_symbol)`, `svi_getter=lambda: svi.get_current_state(active_symbol)` (returns the awaitable consumed by `evaluate_minute`), and `snapshot_getter` to a small sync main.py wrapper. The wrapper does `snap = orchestrator.get_live_specialist_bias()` and returns `snap` only when `_live_specialist_bias_is_current(snap, datetime.now(timezone.utc))` is true, else None; do NOT bind the raw accessor directly. Also pass `event_bus`.

**Current code (verbatim) — the raw accessor (orchestrator.py:564-565):**

```python
    def get_live_specialist_bias(self) -> SpecialistBiasSnapshot | None:
        return self._live_specialist_bias
```

**and the freshness helper the wrapper must apply (verbatim, main.py:253-276):**

```python
def _live_specialist_bias_is_current(snapshot, now: datetime) -> bool:
    if snapshot is None or getattr(snapshot, "parsed_brief", None) is None:
        return False
    if getattr(snapshot.parsed_brief, "malformed", False):
        return False
    session_open = _current_gc_session_open(now)
    if session_open is None:
        return False
    generated_at = getattr(snapshot, "generated_at", None)
    if not isinstance(generated_at, datetime):
        return False
    generated_utc = generated_at if generated_at.tzinfo is not None else generated_at.replace(
        tzinfo=timezone.utc
    )
    generated_utc = generated_utc.astimezone(timezone.utc)
    if generated_utc < session_open:
        return False
    # Hourly freshness TTL: each 10-min signal slot reads a brief younger than
    # ~1h. Briefs generate hourly; if an hour's generation fails (retry-3 + backup
    # chain exhausted), all slots skip until the next hour's fresh retry rather
    # than silently trading on a stale brief. The window is 75 min (not 60) so a
    # brief generated at HH:00 stays valid through the HH:10/20/.../50 slots and
    # the (HH+1):00 generation before being superseded.
    return (now - generated_utc).total_seconds() <= 4500
```
- NEW loop `regime_transition_loop()` (house pattern of `delta_snapshot_loop`): `while True: sleep 15s`; skip unless `ai_config.regime_transition_enabled`; skip unless `active_market_hours.is_open(now)`; evaluate at most once per new wall-clock minute (track `last_minute = int(time.time()//60)`); call `await detector.evaluate_minute(now)`. **The loop template — current code (verbatim, main.py:4243-4259, `delta_snapshot_loop` head):**

```python
    async def delta_snapshot_loop():

        last_sent: datetime | None = None

        while True:
            try:
                now = datetime.now(timezone.utc)
                if not market_data_allowed(now):
                    last_sent = None
                    await asyncio.sleep(30)
                    continue
                if _snapshot_due(
                    last_sent=last_sent,
                    now=now,
                    market_open=active_market_hours.is_open(now),
                    interval_seconds=600,
                ):
```

Register in the task-creation block — **current code (verbatim, main.py:5060-5068; add `regime_transition_task = asyncio.create_task(regime_transition_loop())` among these):**

```python
    liquidity_task = asyncio.create_task(liquidity_snapshot_loop())
    clusterer_checkpoint_task = asyncio.create_task(clusterer_checkpoint_loop())
    level_reaction_tracking_task = asyncio.create_task(level_reaction_tracking_loop())
    svi_task = asyncio.create_task(svi_snapshot_loop())
    absorption_finalize_task = asyncio.create_task(absorption_finalize_loop())
    delta_task = asyncio.create_task(delta_snapshot_loop())
    hedging_task = asyncio.create_task(hedging_snapshot_loop())
    # Single specialist-fed signal loop (the sole production path).
    signal_task = asyncio.create_task(specialist_live_signal_loop())
```
- Add the §1.8 model/row conversion plumbing, but do **not** add `_persist_regime_transition` or a persistence subscription. Commit C installs the one `on_regime_transition` subscriber that makes the advisory decision, sends when warranted, and inserts the row with the final `advisory_sent` value. This is required because the batch writer is INSERT-only (`src/booksmart/main.py:1000-1104`).

### B.3 booksmart_data_models.py — `BdRegimeTransitionModel` per §1.8. OPERATOR-TODO entry: prod `CREATE TABLE booksmart_data.regime_transitions (...)` DDL (additive; prod DARK — runs at next bring-up), plus the env flips (§ Commit D note).

### B.4 Tests `tests/signals/test_regime_transition_loop.py`: with bd_session — the row conversion/model round-trips a confirmed event into the table without introducing a second subscriber (the combined handler integration is pinned in C.4); loop minute-dedup (two evaluations inside the same minute → one detector call — test the guard as a pure function if extracted, else via monkeypatched detector counting calls); flag-off → zero detector calls.

### B.5 Commit B gate
```bash
PYTHONPATH=src python -m pytest tests/signals/ -q                                    # green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_b2.txt  # capture only; terminal prints nothing
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_b2.txt                       # MUST print nothing
grep -n "get_regime_ladder" src/booksmart/indicators/delta/tracker.py | head -3      # MUST show the new method
grep -n "_price_regime_enabled" src/booksmart/indicators/delta/tracker.py | grep -i ladder  # MUST print nothing
```
**STOP-IF (Commit B):** `_compute_state` cannot produce vol input per-row without structural change; or the detector needs anything from the hot feed loop (it must not).

---

## COMMIT C — Watching advisories

**Message:** `telegram: regime WATCH advisories on the signals thread (rate-limited)`

### C.1 bot.py — `broadcast_signal_advisory` per §1.7 (mirror bot.py:645, target `signals_thread_id`).
### C.2 formatters.py — `format_regime_watch_advisory` per §1.7: ONSET `REGIME WATCH` and REVERSAL `REGIME REVERSAL` use the HTML conjunction layout (✓/✗ from the conjunction dict; new-label direction); ESCALATION and VOL_SHIFT use their exact one-line text. Import `PRICE_REGIME_THRESHOLDS` from `booksmart.indicators.delta.price_regime` for the drift-rung text (`src/booksmart/indicators/delta/price_regime.py:26-36`). FADE/FLAP_RESOLVE are rejected by the send matrix before formatting.
### C.3 main.py has exactly one handler `async on_regime_transition(event)` and exactly one `event_bus.subscribe(RegimeTransition, on_regime_transition)` in the handlers block. **The subscription site — current code (verbatim, main.py:3923-3928; add the one new subscribe line among these):**

```python
    event_bus.subscribe(SignalUpdated, on_signal_update)
    event_bus.subscribe(HedgingPressureUpdate, on_hedging)
    event_bus.subscribe(LevelReactionEvent, on_level_reaction)
    event_bus.subscribe(DeltaUpdate, flow_absorption.on_delta_update)
    event_bus.subscribe(LargeTradeFollowThroughAlert, flow_absorption.on_followthrough)
    event_bus.subscribe(SVIUpdate, on_svi_update)
```

(Contrast — the persistence block at main.py:1106-1129 subscribes SEPARATE `_persist_*` closures, e.g. `event_bus.subscribe(SVIAlert, on_svi_alert)` AND `event_bus.subscribe(SVIAlert, _persist_svi_alert)` on consecutive lines :1107-1108. RegimeTransition must NOT follow that two-subscriber pattern — the §1.8/§C.3 single combined handler owns both send and INSERT precisely because two concurrent handlers cannot share the rate-limiter safely.) EventBus creates all async subscriber tasks before awaiting them (`src/booksmart/core/event_bus.py:60-86`), so advisory and persistence must not be separate handlers. The combined handler executes in this exact order:
1. Call a plain synchronous `decide(event, now)` with **no await**. It applies §1.7's send matrix (ONSET/REVERSAL grade ALIGNED/WATCH; VOL ELEVATED→EXPANDED; ESCALATION 30m/1h), checks both rate limits, and consumes the rate-limit token when sending. This step is atomic with respect to the event loop and runs exactly once.
2. If the decision says send, `await bot.broadcast_signal_advisory(format_regime_watch_advisory(...))`.
3. Call `batch_writer.add("regime_transitions", row)` once, with `row["advisory_sent"]` set from the step-1 decision (False when the decision did not send).

Delete/never create `_persist_regime_transition`; do not re-evaluate the send matrix or consume a limiter token during persistence.

### C.4 Tests `tests/test_telegram_formatters.py` additions (house style, `_message_text` helper :48-57): ONSET ALIGNED/WATCH renderings (✓/✗ rows, exact drift rung, NOT A SIGNAL); REVERSAL uses `REGIME REVERSAL`, the new-label direction, and conjunction rows; ESCALATION equals `TREND CONFIRMED ({window}) {direction} — late-entry caution`; VOL_SHIFT equals `VOL EXPANDED ({window}) — expect displacement`. In `tests/signals/test_regime_watch_gating.py`, pin the full send-matrix truth table (grade × kind × window), directional 30-min key `(window, direction)` for ONSET/REVERSAL/ESCALATION, directionless VOL key `(axis, window, new_label)`, the global hourly cap, and that FADE/FLAP_RESOLVE never call the formatter. Handler integration asserts exactly one decision/token consumption per event, one INSERT per event, `advisory_sent=True` only for a step-1 send decision, and False for a rejected decision.

### C.5 Commit C gate
```bash
PYTHONPATH=src python -m pytest tests/signals/ tests/test_telegram_formatters.py -q  # green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_c2.txt  # capture only; terminal prints nothing
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_c2.txt                       # MUST print nothing
grep -n "NOT A SIGNAL" src/booksmart/telegram/formatters.py                          # MUST match (advisory can never read as a signal)
grep -n "PRICE_REGIME_THRESHOLDS" src/booksmart/telegram/formatters.py              # MUST match the import and drift-rung lookup
grep -En "REGIME REVERSAL|TREND CONFIRMED|VOL EXPANDED" src/booksmart/telegram/formatters.py  # MUST match all 3 non-ONSET layouts
grep -n "event_bus.subscribe(RegimeTransition" src/booksmart/main.py | wc -l        # MUST print exactly 1
grep -n "_persist_regime_transition" src/booksmart/main.py                         # MUST print nothing
```
**STOP-IF (Commit C):** anything routes advisories through `broadcast_signal` (would hit signal formatting) or to the briefs thread; or the single handler cannot decide/consume once, then send, then INSERT in that order without another RegimeTransition subscriber.

---

## COMMIT D — TRANSITION_ALIGN activation + operator handoff (REQUIRES Plan 1 A+B merged)

**Message:** `signals: TRANSITION_ALIGN score component live from confirmed aligned onsets`

### D.1 Pre-check: `test -f src/booksmart/signals/emission.py` and the reserved row exists — STOP-ON-GAP otherwise.
### D.2 orchestrator: `note_regime_transition(evt)` + `self._recent_regime_onsets` pruning per §1.5 for ALIGNED ONSET **and REVERSAL** events; extend the already-subscribed single `on_regime_transition` handler to call the setter after its §C.3 decide→send→INSERT sequence (no second `RegimeTransition` subscription); Plan-1 choke-point adapter sets `EmissionInputs.aligned_onset_direction` from the most-recent unexpired qualifying event (REVERSAL uses the new label direction), or None; `emission.py` computes `TRANSITION_ALIGN = +1.0` when that field equals `sig_type`, `-1.0` when it equals `opposite(sig_type)`, else `0.0` (replacing the reserved 0.0 stub — the ONLY sanctioned edit to emission.py's component logic in this sheet).
### D.3 Tests: extend `tests/signals/test_emission_decision.py` — ±1.0/0.0/most-recent-wins/expiry vectors, including an ALIGNED REVERSAL; extend wiring test — an ALIGNED ONSET or REVERSAL noted → next generate_signal decision shows the component using the new direction.
### D.4 `tasks/OPERATOR-TODO.md` dated §: (1) prod DDL from B.3; (2) enable order — per the 2026-07-15 rollout ruling ALL FIVE flip together AT RELAUNCH: `AI_PRICE_REGIME_ENABLED=true AI_VOL_REGIME_ENABLED=true BARS_LOOKBACK_HOURS=25` (prompt exposure, per config.py:298-306 comments) plus `AI_REGIME_TRANSITION_ENABLED=true` (detector+advisories), all in `.env.prod` (the earlier one-session stagger is waived) (LOCAL-only, not a commit — precedent tasks/regime-enable-crosscontext-build-sheet.md); (3) note K/cooldown/decay envs exist for operator tuning ONLY on planning-session instruction. **Takes effect at next process launch — relaunch is operator-only.** (Cross-effect worth telling the operator: the first env pair ALSO lights the frontend's Regime Monitor — its `REGIME_UPDATE` websocket loop reads `get_state()` and broadcasts all-null rungs until these flags flip; the frontend sprint-state carries the mirror note.)
### D.5 `.env.example` — document the five new envs, shipped-dark values (committed docs precedent, regime sheet §A.2 style).
### D.6 Verification artifact (report, NOT a gate): NEW `scripts/replay_regime_transitions.py` — read minute_bars for 2026-07-08 (GCQ6) from the prod DB (read-only), run the detector offline (fake clock, real thresholds), print the confirmed-transition timeline with grades. Append the timeline to `tasks/regime-replay-jul8.md`. Expectation to note in the header (operator judges at checkpoint): a PRICE `REVERSAL` whose new label points UP (new direction LONG), with ELEVATED+ vol, SHOULD appear in the 15:45–17:15 UTC span (the machine-visible reversal window from the dissection); its absence is a planning finding, not an implementer failure.

**OPERATOR CHECKPOINT (HARD STOP):** operator reviews the July-8 replay timeline + advisory renderings before flipping any env (per the 2026-07-15 ruling the flip itself happens at relaunch, so this review is a pre-relaunch step). Weights/window-set changes go back to a planning session; the implementer never adjusts §1 values.

### D.7 Commit D gate
```bash
PYTHONPATH=src python -m pytest tests/signals/ -q                                    # green
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -E '^(FAILED|ERROR) ' | sort -u > /tmp/after_d2.txt  # capture only; terminal prints nothing
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/after_d2.txt                       # MUST print nothing
grep -rn "TRANSITION_ALIGN" src/booksmart/signals/emission.py | wc -l                # >= 1 (row live)
grep -n "AI_REGIME_TRANSITION_ENABLED" .env.example                                  # documented, dark
```
**STOP-IF (Commit D):** Plan 1 files absent; or any path lets a RegimeTransition create/trigger a signal directly.

---

## Gate (all commits)
Zero net-new failures vs `tasks/baseline-tests.txt` after every commit. Untouched: skills/, prompt_builder regime lines, `_emit_delta_update`, BiasStatusTracker, SVI machinery, brief/signal cadence, `broadcast_signal`.

## Deferrals honored
PRICE_REGIME/VOL_REGIME trigger TYPEs, FADE-event consumers, event-driven brief/signal cadence, STALE_PRICE gate clock, FRESH_FLOW component → Plan 3. ES/NQ activation: CDF calibration + onset-study replication COMPLETED 2026-07-15 (empirical seed ladders committed `da10c4f`; vol-gating monotonicity replicates on both — `docs/regime-onset-es-nq-results.md`); activation still awaits seed soak-lock on live data + a separate operator checkpoint — GC first unchanged.

## Post-plan note
Every advisory carries "NOT A SIGNAL". If a future change makes a RegimeTransition emit a tradeable signal without passing through the full emission decision, that change is wrong by definition until a planning session says otherwise.
