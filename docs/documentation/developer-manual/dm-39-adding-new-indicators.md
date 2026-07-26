# Section 39 — Adding New Indicators

> **Scope:** Step-by-step guide for adding a new indicator — event type, calculator, EventBus integration, context engine hook, WebSocket serializer, and frontend component.

---

## 39.1 Overview — The Seven Integration Points

Adding a new indicator requires changes at seven points across the system:

1. **Define an event type** in `src/booksmart/core/types.py`
2. **Write the calculator** class in `src/booksmart/indicators/{name}/`
3. **Subscribe the calculator** to trade/order-book events in `main.py`
4. **Register the event** with `WebSocketServer.EVENT_TYPES`
5. **Add a serializer** in `src/booksmart/websocket/serializers.py`
6. **Expose state** via `ContextEngine.build_context()`
7. **Consume the event** in a new or existing frontend component

---

## 39.2 Step 1 — Define the Event Type

**File:** `src/booksmart/core/types.py`

Add a dataclass following the existing pattern:

```python
@dataclass
class MyIndicatorUpdate:
    instrument: str
    timestamp: datetime
    value: float
    regime: str  # "HIGH" | "MEDIUM" | "LOW"
```

---

## 39.3 Step 2 — Write the Calculator

**File:** `src/booksmart/indicators/my_indicator/calculator.py`

Follow the `VPINCalculator` pattern:
- Constructor accepts the instrument string, `IndicatorConfig`, and `EventBus`
- `on_trade(event: TradeEvent)` is the primary data input (async, subscribed via EventBus)
- Internal state is accumulated and emitted via `event_bus.publish_sync()` or `await event_bus.publish()`
- `get_current_state() -> dict` returns the latest state for `ContextEngine`
- `reset_session()` clears intra-session state

---

## 39.4 Step 3 — Subscribe in `main.py`

**File:** `src/booksmart/main.py`

```python
my_calc = MyIndicatorCalculator(instrument, config, event_bus)
event_bus.subscribe(TradeEvent, my_calc.on_trade)
```

Add the instance to the `indicators` dict so `ContextEngine` can access it.

---

## 39.5 Step 4 — Register the Event Type

**File:** `src/booksmart/websocket/server.py`

Add the new event type to `EVENT_TYPES`:

```python
from booksmart.indicators.my_indicator.calculator import MyIndicatorUpdate

EVENT_TYPES: list[type] = [
    ...
    MyIndicatorUpdate,
]
```

If the event should be replayed to newly connecting clients, add it to `_HISTORY_TYPES` (ring buffer) or `_LATEST_ONLY_TYPES` (snapshot).

---

## 39.6 Step 5 — Add the Serializer

**File:** `src/booksmart/websocket/serializers.py`

Add a branch to `serialize()`:

```python
elif isinstance(event, MyIndicatorUpdate):
    return {
        "eventType": "MY_INDICATOR",
        "instrument": event.instrument,
        "timestamp": event.timestamp.isoformat(),
        "value": event.value,
        "regime": event.regime,
    }
```

---

## 39.7 Step 6 — Add to Context Engine

**File:** `src/booksmart/ai/context_engine.py`

Add the accessor call inside `build_context()`:

```python
context["my_indicator"] = (
    self.my_calc.get_current_state()
    if self.my_calc else None
)
```

Update `_format_context_sections()` in `PromptBuilder` to include the new section in AI prompts.

---

## 39.8 Step 7 — Frontend Integration

**File:** `client/src/services/data-source/DataSource.ts`

Add the new event type:

```typescript
MY_INDICATOR: 'MY_INDICATOR',
```

Create the TypeScript interface in `client/src/types/events.ts`, add a subscription in the relevant component using `useDataSource()`, and update the Zustand store if the indicator needs persistent state or filtering.

**Final check:** Add a mock generator in `client/src/services/mocks/` so the dev-mode `MockOrchestrator` drives the new component with synthetic data.
