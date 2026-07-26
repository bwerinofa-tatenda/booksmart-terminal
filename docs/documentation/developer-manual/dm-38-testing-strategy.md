# Section 38 — Testing Strategy

> **Scope:** Test structure, pytest configuration, async patterns, NATS-dependent test skipping, and test data fixtures.

---

## 38.1 Test Layout

**Directory:** `tests/`

```
tests/
  ai/                      ← AI pipeline tests (context, prompt builder)
  e2e/                     ← End-to-end pipeline tests (synthetic feed)
  feeds/rithmic/           ← MBO handler, trade handler unit tests
  fixtures/                ← Shared JSON fixtures (options chain samples)
  conftest.py              ← Session-scoped event bus, feed mocks
  test_active_instrument_routing.py
  test_briefs_pipeline.py
  test_config_env_aliases.py
  test_briefs_pipeline.py
  ...
```

The test suite runs with `pytest-asyncio` in `asyncio_mode = "auto"` (all `async def` test functions are automatically awaited without the `@pytest.mark.asyncio` decorator).

---

## 38.2 NATS-Dependent Test Skipping

Tests that require `nats-py` or `msgpack` use `pytest.mark.skipif`:

```python
import pytest
try:
    import msgpack
    _HAS_MSGPACK = True
except ImportError:
    _HAS_MSGPACK = False

pytestmark = pytest.mark.skipif(not _HAS_MSGPACK, reason="msgpack not installed")
```

This allows the full test suite to run on developer machines without a NATS broker or `msgpack` installed (538 pass, 16 skip). Docker CI has all dependencies and runs all 554 tests.

---

## 38.3 Async Test Patterns

All indicator tests follow the same pattern:

```python
async def test_vpin_bucket_close():
    bus = EventBus()
    config = VPINConfig.for_gold()
    calculator = VPINCalculator(config, bus)

    for _ in range(config.bucket_volume):
        await calculator.on_trade(make_trade(side=Side.BUY, volume=1))

    state = calculator.get_current_state()
    assert state["buckets_completed"] == 1
```

`make_trade()` helpers in `conftest.py` create minimal `TradeEvent` instances with sensible defaults, reducing boilerplate in individual test functions.

---

## 38.4 Fixtures — Options Chain JSON

**File:** `tests/fixtures/gc_options_chain.json`

A recorded GC options chain snapshot used in options engine tests and UOA detector tests. This fixture allows testing the full options analytics pipeline without network calls. The fixture contains real strike/expiry data with synthetic bid/ask/volume values.

---

## 38.5 E2E Pipeline Tests

**File:** `tests/e2e/test_pipeline.py`

The e2e tests run a synthetic feed through the full indicator stack and verify that expected events appear on the EventBus:

```python
async def test_full_pipeline_produces_vpin_update(synthetic_feed, event_bus):
    received = []
    event_bus.subscribe(VPINUpdate, received.append)
    await run_pipeline(synthetic_feed, event_bus, duration_seconds=10)
    assert len(received) > 0
```

These tests verify integration between components without requiring a live backend. They run in ~5 seconds using the `SYNTHETIC` feed mode.

---

## 38.6 Running Tests

```bash
# All tests (with coverage)
pytest --cov=src/booksmart --cov-report=term-missing

# Single module
pytest tests/test_briefs_pipeline.py -v

# Only non-NATS tests (local dev without msgpack)
pytest -m "not msgpack" tests/
```

**Warning:** Never delete or weaken existing tests without explicit approval. Test failures after a code change indicate a regression, not an overly strict test. Fix the code, not the test.
