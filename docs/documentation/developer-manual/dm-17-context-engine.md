# Section 17 — Context Engine

> **Scope:** This section covers `ContextEngine.build_context()`, the ten data sections it assembles, the derived analytics layer, session snapshot capture, and how stale or missing data is handled.

---

## 17.1 `ContextEngine.build_context()` — Assembling the Full Market Snapshot

**File:** `src/booksmart/ai/context_engine.py`

`ContextEngine` is the data aggregation layer of the AI pipeline. Its single public entry point — `build_context(instrument)` — calls every indicator and data source in the system and returns a structured `dict`. This dict is then passed to `PromptBuilder` to generate the prompts for both the macro and micro AI models.

All dependencies are optional — passed in at construction time and all default to `None`. If a component is unavailable (e.g. options analytics not configured), `build_context()` simply omits that section from the dict. The prompt builder handles absent keys gracefully:

```python
context["delta"] = self.delta_tracker.get_state(instrument) if self.delta_tracker else None
```

The engine is stateless with respect to time — it reads instantaneous state from each component's in-memory structures. It does not maintain any historical window of its own; that is delegated to each indicator's internal state (e.g. `VPINCalculator._vpin_history`, `DeltaTracker._windows`).

**Design Decision:** A single `build_context()` call was preferred over streaming partial context updates because the AI models require a complete snapshot at a fixed point in time. A partial context would produce inconsistent assessments (e.g. delta from 10 seconds ago, VPIN from 30 seconds ago). The cost is that all indicators are queried serially within the async coroutine — acceptable given that each query is an in-memory operation with no I/O.

---

## 17.2 Context Sections: Macro, Positioning, Microstructure, Options, Calendar, Killzone, VPIN, UOA

The full `build_context()` assembly sequence, in order:

| Key | Source | Data |
|---|---|---|
| `"timestamp"` | `datetime.now(UTC)` | ISO 8601 string |
| `"instrument"` | Argument | Symbol (e.g. `"GCM6:COMEX"`) |
| `"delta"` | `DeltaTracker.get_state()` | Multi-timeframe CVD alignment dict |
| `"absorption"` | `AbsorptionDetector.get_recent()` | List of recent `AbsorptionEvent` dicts |
| `"program"` | `DetectionManager.get_current_state()` | Buy/sell program regime and confidence |
| `"vpin"` | `VPINCalculator.get_current_state()` | VPIN value, trend, alert level, bucket stats |
| `"liquidity_markers"` | `LiquidityMarker.get_recent_markers()` | Top resting volume levels |
| `"max_levels"` | `LiquidityMarker.get_max_levels()` | Peak bid/ask resting zones |
| `"heatmap_key_levels"` | `LiquidityHeatmap.get_heatmap_summary()` | Persistent key level list |
| `"heatmap_targets"` | `LiquidityHeatmap.get_heatmap_summary()` | Nearby liquidity targets |
| `"heatmap_dynamics"` | `LiquidityHeatmap.get_heatmap_summary()` | Recent spoof/pull/stack dynamics |
| `"heatmap_regime"` | `LiquidityHeatmap.get_heatmap_summary()` | Liquidity regime classification |
| `"absorption_at_levels"` | `LiquidityHeatmap.get_absorption_at_levels()` | Absorption events cross-referenced with key levels |
| `"options"` | `OptionsEngine.get_latest_snapshot()` | GEX, call/put walls, zero gamma, P/C ratio |
| `"hedging_pressure"` | `OptionsEngine.get_latest_hedging_pressure()` | Score, direction, regime |
| `"calendar"` | `EconomicCalendar.get_upcoming(hours=4)` | Events in the next 4 hours |
| `"macro"` | `_build_macro_context()` | Holiday info (if any) |
| `"killzone"` | `KillzoneScheduler.get_current_killzone()` | Active killzone name, multiplier, low-liquidity flag |
| `"session"` | `KillzoneScheduler.get_current_session()` | `"ASIA"`, `"LONDON"`, `"NEW_YORK"`, `"OFF_HOURS"` |
| `"derived"` | `_compute_derived()` | Computed analytics (see Section 17.3) |
| `"previous_session"` | `_previous_session_snapshot` | Summary of the previous session if captured |

---

## 17.3 Context Versioning and Stale-Data Handling

There is no explicit version field or TTL enforcement in the context dict — this is an area of known simplicity vs. a production hardening trade-off.

**Current approach:** Each component's accessor returns its *latest known state* regardless of age. `DeltaTracker.get_state()` returns the last computed alignment even if no trade has arrived in 10 minutes. This is intentional for most components: in low-volume overnight sessions, the last known state is more useful than an empty response.

**Exception — options data:** `OptionsEngine.get_latest_snapshot()` returns `None` if no chain has been fetched yet (before the first polling cycle). The prompt builder checks for `None` and omits the options section.

**Exception — calendar events:** `EconomicCalendar.get_upcoming(hours=4)` returns an empty list if the calendar has not been refreshed today. The prompt builder includes a note about unavailable calendar data in this case.

**Staleness detection for VPIN and absorption:** Both include `timestamp` fields in their returned dicts. The prompt builder formats these timestamps and the AI model can infer staleness from the time gap. No programmatic stale-data suppression is applied.

**Warning:** If `build_context()` is called before `main.py` has finished the startup sequence (indicators initialised, feed subscribed), most sections will return `None` or empty. The context will be thin but valid. This can happen if a killzone fires within the first few seconds of startup — the AI will generate a low-quality signal. The `warm_up_buckets` guard on VPIN is the only explicit warm-up gate; all other indicators provide whatever state they have.

---

The derived analytics computed by `_compute_derived()` translate raw indicator state into a few pre-computed labels:

| Key | Derivation |
|---|---|
| `"liquidity_ratio"` | `bid_volume / ask_volume` from `max_levels` |
| `"bid_liquidity_pct"` | `bid_volume / total` |
| `"nearest_support"` | Closest key level with role `"support"` |
| `"nearest_resistance"` | Closest key level with role `"resistance"` |
| `"liquidity_regime"` | From `heatmap_regime["regime"]` |
| `"flow_toxicity"` | `"NORMAL"` / `"ELEVATED"` / `"HIGH"` / `"EXTREME"` derived from `vpin` value |
| `"day_of_week"` | e.g. `"Wednesday"` |
| `"is_friday"` | Boolean — Friday trading has different profile |
| `"is_monday"` | Boolean — Monday gap risks |

These derived fields are injected into the prompt as pre-digested labels, saving the AI model from recomputing them and reducing prompt length.
