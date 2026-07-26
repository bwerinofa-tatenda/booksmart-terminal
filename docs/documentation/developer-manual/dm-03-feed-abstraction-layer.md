# Section 3 — Feed Abstraction Layer

> **Scope:** This section covers the `BaseFeed` abstract interface, the three concrete feed implementations that implement it, the event type system they share, the `ActiveInstrumentProvider` singleton, and the `GCContractCalendar` that drives automatic contract roll logic. These modules form the lowest layer of the data pipeline: everything above them — every indicator, every WebSocket message, every AI context snapshot — depends exclusively on what this layer produces.

---

## 3.1 BaseFeed Interface — `connect`, `subscribe`, `stream`, `disconnect`

**File:** `src/booksmart/feeds/base.py`

`BaseFeed` is a six-method abstract base class. Every feed in the system — live, recorded, or fully fabricated — must implement it without exception. The current implementations are:

| Class | Module | Purpose |
|---|---|---|
| `NatsFeed` | `feeds/nats_feed.py` | Live production data from C# bridge |
| `ReplayFeed` | `feeds/simulator/replay_feed.py` | JSONL file playback for testing |
| `SyntheticFeed` | `feeds/simulator/synthetic_feed.py` | Generated gold futures data for early dev |

### The Contract

```python
class BaseFeed(ABC):
    async def connect(self) -> None: ...
    async def disconnect(self) -> None: ...
    async def subscribe(self, instruments: list[str]) -> None: ...
    async def unsubscribe(self, instruments: list[str]) -> None: ...
    def stream(self) -> AsyncIterator[TradeEvent | OrderBookEvent | BBOEvent]: ...
    def is_connected(self) -> bool: ...
    def get_status(self) -> dict: ...
```

#### Lifecycle

`connect()` is called once to establish the underlying transport — a NATS connection, opening a file handle, or simply setting an internal flag. It is an async coroutine in all three implementations. After `connect()` returns successfully, `is_connected()` must return `True`.

`subscribe(instruments)` hands the feed a list of instrument strings in `"SYMBOL:EXCHANGE"` format (e.g., `"GCJ6:COMEX"`). For `ReplayFeed` and `SyntheticFeed`, this is bookkeeping only — the underlying data source is already fixed. For the live NATS feed, this drives actual subscription messages downstream.

`stream()` is the heart of the interface. It is declared to return `AsyncIterator[TradeEvent | OrderBookEvent | BBOEvent]`, meaning callers consume it with `async for event in feed.stream()`. The generator runs until `disconnect()` is called or the underlying source exhausts itself. The union return type is intentional: callers must pattern-match (or `isinstance`-check) to handle each event subtype.

`disconnect()` must be idempotent and graceful. After it returns, `is_connected()` returns `False` and the `stream()` generator must stop yielding.

`get_status()` returns a plain `dict` used by the `/status` health endpoint. Each implementation provides feed-type-specific keys (e.g., `ReplayFeed` exposes `events_replayed`, `loop_count`, and `duration_seconds`; `SyntheticFeed` exposes `current_price` and `active_orders`).

#### Event Types

All three event types are `@dataclass`-decorated and defined in `src/booksmart/core/types.py`:

- **`TradeEvent`** — a single executed trade: `instrument`, `exchange_timestamp`, `price`, `volume`, `side` (a `Side` enum: `BUY` or `SELL`), and optional `trade_id`.
- **`OrderBookEvent`** — a single MBO (Market-By-Order) update: `instrument`, `timestamp`, `order_id`, `action` (`ADD`, `MODIFY`, or `DELETE`), `side`, `price`, and `size`. This is the raw order-level feed, not an aggregated ladder.
- **`BBOEvent`** — a best bid/offer snapshot: `instrument`, `timestamp`, `bid`, `bid_size`, `ask`, `ask_size`.

> **Design Decision:** The choice of a union return type over a single polymorphic `MarketEvent` base class is deliberate. It forces every consumer to explicitly decide how to handle each case, making it impossible to accidentally swallow `OrderBookEvent`s when you only care about trades. The tradeoff is slightly more verbose consumer code. A single `MarketEvent` base would have been cleaner to pass around but would have hidden the structural differences between a raw MBO tick and a BBO snapshot behind an opaque interface.

> **Assumptions:** `BaseFeed` makes no assumptions about thread safety. All implementations are designed for use in a single asyncio event loop. Calling `stream()` from multiple coroutines simultaneously is undefined.

> **Warnings & Constraints:** `stream()` is declared as returning `AsyncIterator` but the ABC signature uses a plain `def`, not `async def`. Concrete implementations must use `async def stream(self)` with `yield` or return an appropriate async generator — the ABC does not enforce the generator protocol, only the return annotation. If a new implementation forgets this and returns a non-async iterable, failures will appear at runtime, not at class instantiation.

> **Scalability:** At 10× data volume (e.g., subscribing to ten GC-equivalent symbols simultaneously), the single `async for` loop on `stream()` becomes a bottleneck because all event types from all instruments are serialized through one generator. The interface would need to evolve — likely to a multi-instrument fan-in pattern or a per-instrument channel model — to handle that volume. The current design is intentionally scoped to a single-instrument trading system.

---

## 3.2 Why a Unified Feed Interface (Seamless Mode Switching)

The most immediate consequence of `BaseFeed` is that the rest of the codebase — every indicator, the NATS bridge consumer, the WebSocket broadcaster — is wired to a `BaseFeed` reference, never to `NatsFeed` or any concrete class. The docstring of `BaseFeed` states this plainly:

> *"All indicators and the rest of the system depend ONLY on this interface, never on Rithmic directly. This means the entire system can be developed and tested end-to-end before the Rithmic account is approved."*

This is not an idealistic aspiration; it is a hard requirement driven by the onboarding reality of Rithmic broker accounts, which can take weeks to approve. Blocking all development on live-data availability would be catastrophic for iteration speed.

### The Three Modes

**Live mode (`NATSFeed`):** Connects to a NATS server that bridges data from a C# Rithmic process. Requires a running NATS instance and a valid Rithmic session. `stream()` yields events deserialized from MessagePack-encoded messages published over NATS subjects.

**Replay mode (`ReplayFeed`):** Opens a JSONL file where each line is a JSON object with a `type` field (`"trade"`, `"order_book"`, or `"bbo"`). Events are yielded at their original wall-clock timing when `speed=1.0`, accelerated at `speed=10.0`, or fire-hosed at `speed=0`. The `loop=True` option makes the file replay indefinitely, which is useful for sustained indicator testing without managing multiple files.

**Synthetic mode (`SyntheticFeed`):** Requires no external data at all. It generates a random-walk price stream with configurable `base_price`, `volatility`, and `trade_frequency`. It seeds an initial order book via `_seed_order_book()` and maintains `_active_orders` as a dict of order IDs to order state, churning through ADD/MODIFY/DELETE events via `_generate_ob_churn()`. It even simulates absorption bursts via `_generate_absorption()`, which fires a cluster of trades at a single price level with a configurable probability (`absorption_probability=0.02` per second by default).

### Switching Between Modes

Because all three classes share the identical `BaseFeed` interface, switching is a single line of code at the composition root. A typical startup sequence might look like:

```python
# Development (no Rithmic account yet)
feed: BaseFeed = SyntheticFeed(SyntheticConfig(base_price=2400.0))

# Integration testing
feed: BaseFeed = ReplayFeed("data/gc_session_20260401.jsonl", speed=5.0)

# Production
feed: BaseFeed = NATSFeed(config)  # wired via nats_feed.py

await feed.connect()
await feed.subscribe(["GCJ6:COMEX"])
async for event in feed.stream():
    ...  # same code in all three cases
```

> **Design Decision:** The alternative considered is a feature-flag or environment-variable-driven `if/elif` block in a factory function that selects the feed type. This was rejected in favor of explicit injection at the composition root. The factory approach obscures which feed is active at runtime and makes testing harder — you cannot inject a `SyntheticFeed` into a unit test without fighting the factory. Dependency injection at construction time costs nothing here.

> **Assumptions:** All three feeds assume that the consumer drains `stream()` faster than events are produced. `ReplayFeed` will block the event loop in the `asyncio.sleep` timing calls if the consumer is slow. `SyntheticFeed` similarly uses `asyncio.sleep(interval)` where `interval = 1.0 / trade_frequency`. Neither implements backpressure.

> **Warnings & Constraints:** `ReplayFeed._parse_event()` silently skips malformed lines with a `logger.debug` call. In a replay session with a corrupt JSONL file, you can lose a large fraction of events with no visible warning at INFO level. Always validate replay files before a session. Additionally, `ReplayFeed` caps individual inter-event sleep delays at `min(delay, 5.0)` seconds — gaps longer than 5 seconds in the original recording are truncated. This is intentional (to avoid stalls) but means replay timing is not perfectly faithful for low-activity overnight sessions.

> **Scalability:** `SyntheticFeed` stores all active order book orders in `_active_orders: dict[str, dict]`. At `depth_levels=10` and `orders_per_level=5` (the defaults), the seeded book contains 100 orders. At 10× churn rate, this dict grows unboundedly unless DELETE events keep pace with ADDs — the probability weighting (`action_roll < 0.4` → ADD, `< 0.7` → MODIFY, else DELETE) means adds outpace deletes at low order-book size but self-correct once the book is populated. This is acceptable for simulation but would be a memory concern if configured with very large depth levels over a long session.

---

## 3.3 `ActiveInstrumentProvider` — Contract Auto-Roll Logic (`GCContractCalendar`)

**Files:**
- `src/booksmart/core/active_instrument.py`
- `src/booksmart/core/contract_calendar.py`

### The Problem

Futures contracts expire. For CME Gold (`GC`), active contracts exist for February, April, June, August, October, and December. When a contract approaches its First Notice Date, traders holding long positions must roll to the next contract or risk physical delivery. The system needs to know which contract symbol to subscribe to at any given moment — and that answer changes approximately every two months.

Hardcoding a symbol like `"GCJ6:COMEX"` anywhere in the codebase (outside of `types.py` placeholder constants) creates a maintenance trap. The `ActiveInstrumentProvider` class eliminates this trap by being the single, authoritative source of truth for the current instrument string.

### `ActiveInstrumentProvider`

```python
provider = ActiveInstrumentProvider(roll_days=5, root_symbol="GC", exchange="COMEX")
instrument = provider.get_active_instrument()  # → "GCJ6:COMEX"
info = provider.get_info()                     # → ActiveInstrumentInfo(...)
```

The class wraps a `GCContractCalendar` instance and exposes a clean API:

| Method | Returns | Notes |
|---|---|---|
| `get_active_instrument(as_of)` | `str` | Full `"SYMBOL:EXCHANGE"` string |
| `get_symbol(as_of)` | `str` | Symbol only, e.g. `"GCJ6"` |
| `get_info(as_of)` | `ActiveInstrumentInfo` | Full dataclass with roll countdown |
| `should_roll(as_of)` | `bool` | True if within roll window |
| `days_until_roll(as_of)` | `int` | Negative means already in window |
| `check_for_roll(as_of)` | `str \| None` | Detects changes; fires callbacks |
| `on_instrument_change(callback)` | `None` | Registers `(old, new) -> None` listener |
| `get_contract_chain(as_of, count)` | `list[FuturesContract]` | Next N contracts from front month |

The `as_of` parameter on every date-sensitive method defaults to `date.today()`. This makes the provider trivially testable: pass any historical date and you get the deterministic correct answer.

### The Override Mechanism

`ActiveInstrumentProvider` supports a manual override via the `contract_override` constructor argument, or via `RITHMIC_CONTRACT_OVERRIDE` when constructed with `from_env()`:

```python
# Force a specific contract regardless of calendar logic
provider = ActiveInstrumentProvider(contract_override="GCM6:COMEX")
provider.should_roll()  # Always returns False when override is set
```

When an override is active, `get_active_instrument()` returns it directly, bypassing all calendar math entirely. `should_roll()` is hard-coded to `False`. This is the escape hatch for manual intervention during unusual market situations — e.g., when the calendar's roll timing is inappropriate for a specific trading session.

### The Singleton

A module-level singleton is provided for convenience:

```python
# active_instrument.py
_provider: ActiveInstrumentProvider | None = None

def get_active_instrument_provider() -> ActiveInstrumentProvider:
    global _provider
    if _provider is None:
        _provider = ActiveInstrumentProvider.from_env()
    return _provider

def get_active_instrument() -> str:
    return get_active_instrument_provider().get_active_instrument()
```

`from_env()` reads three environment variables: `RITHMIC_CONTRACT_OVERRIDE`, `RITHMIC_ROLL_DAYS` (default `5`), and `RITHMIC_ROOT_SYMBOL` (default `"GC"`). Any component that needs the current instrument calls `get_active_instrument()` and gets the right answer without knowing anything about calendars, roll windows, or environment variables.

### `ActiveInstrumentInfo`

`get_info()` returns an `ActiveInstrumentInfo` dataclass:

```python
@dataclass
class ActiveInstrumentInfo:
    instrument: str        # "GCJ6:COMEX"
    symbol: str            # "GCJ6"
    exchange: str          # "COMEX"
    contract: FuturesContract
    is_override: bool
    days_until_roll: int   # Negative = already in roll window
```

This is the preferred type to pass around when downstream code needs more than just the symbol string — for example, the `days_until_roll` field can be surfaced in a monitoring dashboard to alert operators ahead of an impending roll.

### Change Detection and Callbacks

`check_for_roll()` compares `get_active_instrument()` against the last-seen value (`_last_instrument`). If the instrument has changed, it logs the transition and fires all registered callbacks:

```python
provider.on_instrument_change(lambda old, new: logger.info("Rolling: %s → %s", old, new))
provider.check_for_roll()  # Call this periodically (e.g., on a scheduler)
```

Callbacks are called synchronously. If a callback raises, the exception is caught and logged, and remaining callbacks continue to fire.

> **Design Decision:** The decision to make `ActiveInstrumentProvider` environment-variable driven (via `from_env()`) rather than pure configuration objects was made to integrate naturally with the Docker Compose deployment model used in production. All runtime configuration is injected via `.env` files. The `from_env()` classmethod is the seam between the infrastructure and the application code.

> **Assumptions:** The provider assumes it is initialized once per process and that `_last_instrument` starts as `None`. This means the first call to `check_for_roll()` never fires callbacks, even if the instrument has "changed" from nothing — this is the correct behavior, as there is no prior state to roll from.

> **Warnings & Constraints:** The override parsing code in `get_info()` contains a year-decade assumption that is worth noting explicitly:
> ```python
> year = 2020 + year_digit if year_digit >= 0 else 2030 + year_digit
> ```
> The single-digit year in CME symbols (e.g., the `6` in `GCJ6`) maps to 2026. The code assumes the 2020s decade. A contract from 2030 onward (e.g., `GCJ0` meaning April 2030) would parse incorrectly. This is a known simplification that must be revisited before the end of the decade.

> **Scalability:** The provider is designed for a single active instrument at a time. Multi-instrument strategies (e.g., simultaneously trading GC, ES, and NQ) would need either multiple provider instances — one per root symbol — or a refactored multi-symbol provider. The singleton pattern (`_provider`) would need to become a `dict[str, ActiveInstrumentProvider]` keyed by root symbol.

---

## 3.4 Contract Symbol Format and Roll Window Calculation

**File:** `src/booksmart/core/contract_calendar.py`

### `FuturesContract` — The Canonical Contract Representation

`FuturesContract` is a frozen dataclass (immutable by design):

```python
@dataclass(frozen=True)
class FuturesContract:
    symbol: str            # "GCJ6"
    root: str              # "GC"
    month_code: str        # "J"
    year: int              # 2026
    exchange: str          # "COMEX"
    expiry_date: date      # Last Trading Date (LTD)
    first_notice_date: date

    @property
    def instrument(self) -> str:
        return f"{self.symbol}:{self.exchange}"  # "GCJ6:COMEX"
```

The `frozen=True` choice is meaningful: a `FuturesContract` represents a fact about an exchange-defined contract, and facts should not be mutated. It also makes instances safe to use as dict keys or in sets if needed.

### Symbol Format

CME Gold futures symbols follow this compact encoding:

```
GC  J  6
^^  ^  ^
|   |  Year digit (last digit of year: 6 → 2026)
|   Month code (see table below)
Root symbol
```

`GCContractCalendar` stores the complete month-code-to-number mapping across all CME symbols:

```python
MONTH_CODE_TO_NUM = {
    "F": 1,  "G": 2,  "H": 3,  "J": 4,
    "K": 5,  "M": 6,  "N": 7,  "Q": 8,
    "U": 9,  "V": 10, "X": 11, "Z": 12,
}
```

GC specifically trades only in even months (`GC_MONTH_CODES = ("G", "J", "M", "Q", "V", "Z")`), corresponding to February, April, June, August, October, and December. `get_front_month()` will only ever return contracts from this subset.

`build_symbol()` assembles the string:

```python
def build_symbol(self, root: str, month_code: str, year: int) -> str:
    year_digit = year % 10
    return f"{root}{month_code}{year_digit}"
# build_symbol("GC", "J", 2026) → "GCJ6"
```

### Expiry Date Calculation

GC's Last Trade Date (LTD) is the **3rd-to-last business day of the month prior to the contract month**. `calculate_expiry()` implements this:

1. Determine the month prior to the contract month (handles January → December of prior year).
2. Find the last calendar day of that prior month.
3. Walk backward from that day counting only business days until the 3rd is reached.

The business day check (`_is_business_day()`) excludes weekends and a hardcoded set of US market holidays computed per-year in `_get_us_holidays()`. Holidays include: New Year's Day (observed), MLK Day, Presidents Day, Good Friday, Memorial Day, Juneteenth (observed), Independence Day (observed), Labor Day, Thanksgiving, and Christmas (observed). Easter Sunday is computed using the Anonymous Gregorian algorithm implemented directly in `_easter_sunday()`.

### First Notice Date Calculation

The First Notice Date (FND) is the **last business day of the month two calendar months prior to the contract month**. `calculate_first_notice()` mirrors the expiry calculation but counts back two months instead of one, then finds the last business day of that month using `_nth_last_business_day(last_day, 1)`.

For GCJ6 (April 2026):
- Contract month: April 2026
- Two months prior: February 2026
- Last business day of February 2026: the FND

For GCM6 (June 2026):
- Two months prior: April 2026
- Last business day of April 2026: the FND

### Roll Window Calculation

The roll window begins `roll_days` business days before the First Notice Date. `days_until_roll()` computes this:

```python
def days_until_roll(self, as_of: date) -> int:
    front = self.get_front_month(as_of)
    roll_start = self._subtract_business_days(front.first_notice_date, self.roll_days)
    return (roll_start - as_of).days
```

A return value of `0` or negative means the roll window has started — `should_roll()` returns `True` in that case. The default `roll_days=5` means rolling begins 5 business days (roughly one calendar week) before FND. This is controlled by `RITHMIC_ROLL_DAYS` in the environment.

`_subtract_business_days()` walks backward calendar-day by calendar-day, decrementing the business-day counter only on days where `_is_business_day()` returns `True`.

### `get_front_month()` — The Core Lookup

This is the method everything else depends on. It starts from the current month/year and iterates forward through GC contract months:

```python
def get_front_month(self, as_of: date) -> FuturesContract:
    year, month = as_of.year, as_of.month
    for _ in range(12):  # max 12 iterations
        # snap month to next valid GC contract month
        # build FuturesContract for that month
        # if as_of < contract.first_notice_date: return it
        # else: advance to next contract month
    raise ValueError(...)
```

The critical boundary condition: the front month changes not on expiry, but when `as_of >= first_notice_date`. This is by design — by the time First Notice arrives, any long speculator must have already exited to avoid delivery risk. The roll window (configurable via `roll_days`) provides advance warning before this hard boundary.

The maximum-12-iterations guard exists in case of a logic bug causing an infinite loop. In practice the loop exits in 1–2 iterations for any sane `as_of` date.

> **Design Decision:** The calendar is fully computed on the fly — there is no cached lookup table of expiry/FND dates. This keeps the code simple and means it works for any future year without maintenance. The tradeoff is that every call to `get_front_month()` re-runs the date arithmetic. For a system that calls this on a scheduler every few minutes (not on every tick), this is acceptable. If called on every event in a high-frequency loop, the result should be cached externally.

> **Assumptions:** `_get_us_holidays()` computes holidays for a single year at a time and does not cache the result. The holiday set is a simplified approximation: it covers major US market holidays but does not handle every CME-specific closure (e.g., half-day sessions, early closures). The code's own comments note: *"For production, use pandas_market_calendars."* This simplification can cause off-by-one errors on expiry or FND calculation in years with unusual holiday configurations.

> **Warnings & Constraints:** The month-code year-digit encoding `year % 10` produces the same symbol for 2026 and 2036 (`GCJ6` in both cases). The calendar itself uses the full `year: int` field internally and is unambiguous. The collision only matters when parsing a symbol string back into a contract — as seen in the override parsing code in `ActiveInstrumentProvider.get_info()`, where the decade assumption `2020 + year_digit` must be revisited for 2030+ contracts. Within `GCContractCalendar` itself, all operations use the full year and are unaffected. Furthermore, `get_next_contract()` assumes only the six GC even-month codes are valid inputs — passing an odd-month code to `GC_CONTRACT_MONTHS.index(current_month)` will raise a `ValueError`.

> **Scalability:** The calendar is stateless and pure. It can be called from multiple coroutines without synchronization. Scaling to cover additional root symbols (ES, NQ, CL) would require either subclassing `GCContractCalendar` or generalizing it into a `FuturesCalendar` base that accepts contract-month sets and expiry rules as parameters. The current class is GC-specific by design, with `ROOT = "GC"` and `EXCHANGE = "COMEX"` as class variables and the even-months constraint baked in as `GC_CONTRACT_MONTHS`.
