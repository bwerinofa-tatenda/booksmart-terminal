# U13: P6, the alert write (three commits and a mutation pass)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U13-alert-write.md`.

**What and why.** A monitoring alert that fires today exists only as a Telegram message and a log
line, and docker rotates the log. U12 added the `monitoring_alerts` table; this unit writes one row
to it for every alert that fires, on all four alert paths: the threshold rules, the feed-reconnect
rate, the indicator reset, and the slow options pipeline. The row is queued on the recorder's writer
after the alert is rendered and before it is sent. Queuing never waits on the database, so the alert
is never held back; a failed queue is logged and the alert still goes out; and a failed send still
leaves its row. This is a persistence write on the alert path, so the unit ends with a mutation
pass. It makes three commits, then the pass:

1. **P (prefactor):** the three alert methods take the row's rule, reading and time as keyword
   arguments, and every caller passes them. Nothing reads them yet and no behaviour changes. The
   one test line that calls a changed method passes the three arguments too; its asserts don't
   change.
2. **R (red):** a new test file pins one stored row per alert on each of the four paths, its
   fields, the unrendered text as its message, a failed write and a failed send, a service with no
   writer, and the recorder writing the row to `monitoring_alerts`. Nine tests fail.
3. **G (green):** `_record_alert` queues the row in `_send_monitoring_alert`, and the recorder
   learns the table.
4. **M (mutation, no commit):** fourteen single changes to P's and G's code. Each is applied, the
   tests run and must fail, and the change is reverted, leaving the tree clean.

Every change is given below as exact text. Change no other line of these files, and change no other
file: `src/booksmart/monitoring/service.py`, `tests/test_monitoring.py`,
`tests/test_monitoring_alert_write.py` (new), `src/booksmart/recorder/batch_writer.py`.

---

## Step P (prefactor): the alert methods carry the row's fields

#### P.1 EDIT `src/booksmart/monitoring/service.py`

```find
                await self._send_monitoring_alert(severity, message)
```

```replace
                await self._send_monitoring_alert(
                    severity, message, rule=state_key, value=value, at=now
                )
```

#### P.2 EDIT `src/booksmart/monitoring/service.py`

```find
    def _safe_alert(self, text: str, *, severity: str) -> None:
```

```replace
    def _safe_alert(
        self, text: str, *, severity: str, rule: str, value: float | None, at: datetime
    ) -> None:
```

#### P.3 EDIT `src/booksmart/monitoring/service.py`

```find
            loop.create_task(self._deliver_alert(text, severity=severity))
```

```replace
            loop.create_task(
                self._deliver_alert(text, severity=severity, rule=rule, value=value, at=at)
            )
```

#### P.4 EDIT `src/booksmart/monitoring/service.py`

```find
    async def _send_monitoring_alert(self, severity: str, text: str) -> None:
        rendered = format_monitoring_alert(
            severity, text, instrument=_active_product_id()
        )
        await self._bot.broadcast_monitoring(rendered, severity=severity)

    async def _deliver_alert(self, text: str, *, severity: str) -> None:
        try:
            await self._send_monitoring_alert(severity, text)
        except Exception:
            logger.exception("monitoring.alert_send_failed")
```

```replace
    async def _send_monitoring_alert(
        self, severity: str, text: str, *, rule: str, value: float | None, at: datetime
    ) -> None:
        rendered = format_monitoring_alert(
            severity, text, instrument=_active_product_id()
        )
        await self._bot.broadcast_monitoring(rendered, severity=severity)

    async def _deliver_alert(
        self, text: str, *, severity: str, rule: str, value: float | None, at: datetime
    ) -> None:
        try:
            await self._send_monitoring_alert(
                severity, text, rule=rule, value=value, at=at
            )
        except Exception:
            logger.exception("monitoring.alert_send_failed")
```

#### P.5 EDIT `src/booksmart/monitoring/service.py`

```find
            f"(total {self._feed_reconnects})",
            severity="WARNING",
        )
```

```replace
            f"(total {self._feed_reconnects})",
            severity="WARNING",
            rule="feed.reconnect_rate",
            value=float(len(self._reconnect_window)),
            at=now,
        )
```

#### P.6 EDIT `src/booksmart/monitoring/service.py`

```find
        self._safe_alert(f"Indicator state reset ({reason})", severity="INFO")
```

```replace
        self._safe_alert(
            f"Indicator state reset ({reason})",
            severity="INFO",
            rule="indicator.reset",
            value=None,
            at=datetime.now(timezone.utc),
        )
```

#### P.7 EDIT `src/booksmart/monitoring/service.py`

```find
        self._safe_alert(text, severity="WARNING")
```

```replace
        self._safe_alert(
            text,
            severity="WARNING",
            rule="options.pipeline_duration_ms",
            value=float(duration_ms),
            at=now,
        )
```

#### P.8 EDIT `tests/test_monitoring.py`

```find
        await svc._deliver_alert("Feed reconnect rate high", severity="CRITICAL")
```

```replace
        await svc._deliver_alert(
            "Feed reconnect rate high",
            severity="CRITICAL",
            rule="feed.reconnect_rate",
            value=2.0,
            at=datetime(2026, 6, 9, 13, 0, tzinfo=timezone.utc),
        )
```

### Run step P

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md P`
   - Expect eight `OP` lines, `OP P.1 EDIT src/booksmart/monitoring/service.py` to `OP P.7 EDIT
     src/booksmart/monitoring/service.py`, then `OP P.8 EDIT tests/test_monitoring.py`; then `APPLY P
     ok ops=8 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring.py --tb=line`
   - Expect: `106 passed`, then `CHECK pytest exit=0`. That is the file's count before this unit;
     nothing reads the new arguments yet.
3. `node tasks/tower-plan/check.mjs ruff src/booksmart/monitoring/service.py tests/test_monitoring.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U13-alert-write.md P`
   - Expect: `STAGED M	src/booksmart/monitoring/service.py` and `STAGED M	tests/test_monitoring.py`;
     the commit hook's `All checks passed!`; git's own `[<branch> <sha>] refactor(monitoring): ...`
     summary with `2 files changed, 42 insertions(+), 9 deletions(-)`; then `COMMIT P ok sha=<sha>
     files=2`. The nine deletions are the eight lines P replaced in `service.py` and the one test
     line.

#### P COMMIT

```message
refactor(monitoring): thread alert details through to the send

The three alert methods, _safe_alert, _deliver_alert and
_send_monitoring_alert, take the alert's rule, its reading and the
time it fired as keyword arguments with no defaults, and every caller
passes them: the threshold path its rule id, reading and cycle time,
and the reconnect, indicator-reset and slow-pipeline sites a rule name
of their own. Nothing reads them yet; the next two commits pin and
add the stored row that does. One test call follows the signature.

Step P of U13 in tasks/tower-plan.md.
```

---

## Step R (red): the tests expect one stored row per alert

#### R.1 CREATE `tests/test_monitoring_alert_write.py`

```file
"""Each monitoring alert that fires leaves one row in monitoring_alerts.

The row is queued before the Telegram send, so a failed send still leaves its
row, and a failed write never holds the alert back.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from booksmart.core.models import MonitoringAlertModel
from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import _THRESHOLDS, MonitoringService
from booksmart.recorder.batch_writer import BatchWriter

_SERVICE_LOGGER = "booksmart.monitoring.service.logger"
_T0 = datetime(2026, 9, 21, 14, 0, tzinfo=timezone.utc)
_FEED_AGE_WARNING = "bridge.feed_age_seconds.warning"


class _Writer:
    """Records every row offered to it; told to fail, it raises as a dead queue would."""

    def __init__(self, *, fail: bool = False) -> None:
        self.fail = fail
        self.attempts: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> bool:
        self.attempts.append((table_key, row))
        if self.fail:
            raise RuntimeError("writer queue gone")
        return True


class _Session:
    def __init__(self) -> None:
        self.executed: list[object] = []

    async def execute(self, stmt) -> None:
        self.executed.append(stmt)


class _SessionFactory:
    def __init__(self) -> None:
        self.session = _Session()

    def __call__(self):
        return self

    async def __aenter__(self):
        return self.session

    async def __aexit__(self, exc_type, exc, tb):
        return False


def _service(writer):
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    service = MonitoringService(
        bot=bot, registry=MetricsRegistry(), batch_writer=writer, instrument="ES"
    )
    return service, bot


async def _fire_feed_age_warning(service) -> None:
    """90 s late for 121 s: over the WARNING rule's 60 s line for its 120 s sustain."""
    await service._evaluate_thresholds({"bridge.feed_age_seconds": 90.0}, _T0)
    await service._evaluate_thresholds(
        {"bridge.feed_age_seconds": 90.0}, _T0 + timedelta(seconds=121)
    )


async def _drain() -> None:
    """Let the alert task that ``_safe_alert`` schedules run to its end."""
    for _ in range(3):
        await asyncio.sleep(0)


def _only_row(writer: _Writer) -> dict:
    rows = [row for table, row in writer.attempts if table == "monitoring_alerts"]
    assert len(rows) == 1, f"expected one monitoring_alerts row, got {writer.attempts!r}"
    return rows[0]


def _fields(row: dict) -> dict:
    return {key: row[key] for key in ("at", "instrument", "severity", "rule", "value")}


async def test_a_threshold_alert_records_its_rule_reading_and_cycle_time():
    writer = _Writer()
    service, _ = _service(writer)

    await _fire_feed_age_warning(service)

    assert _fields(_only_row(writer)) == {
        "at": _T0 + timedelta(seconds=121),
        "instrument": "ES",
        "severity": "WARNING",
        "rule": _FEED_AGE_WARNING,
        "value": 90.0,
    }


async def test_the_row_keeps_the_alert_text_not_the_rendered_message():
    writer = _Writer()
    service, _ = _service(writer)

    await _fire_feed_age_warning(service)

    rule = next(rule for rule in _THRESHOLDS if rule.get("id") == _FEED_AGE_WARNING)
    assert _only_row(writer)["message"] == rule["template"].format(value=90.0)


async def test_the_row_fills_every_column_but_the_key():
    """The key set is the contract with migration 0048's table."""
    writer = _Writer()
    service, _ = _service(writer)

    await _fire_feed_age_warning(service)

    columns = {column.name for column in MonitoringAlertModel.__table__.columns}
    assert set(_only_row(writer)) == columns - {"id"}


async def test_a_reconnect_storm_records_the_window_count():
    writer = _Writer()
    service, _ = _service(writer)

    service.record_feed_reconnect(now=_T0)
    service.record_feed_reconnect(now=_T0 + timedelta(minutes=10))
    await _drain()

    assert _fields(_only_row(writer)) == {
        "at": _T0 + timedelta(minutes=10),
        "instrument": "ES",
        "severity": "WARNING",
        "rule": "feed.reconnect_rate",
        "value": 2.0,
    }


async def test_an_indicator_reset_records_no_reading():
    writer = _Writer()
    service, _ = _service(writer)

    with patch("booksmart.monitoring.service.datetime") as clock:
        clock.now.return_value = _T0
        service.notify_indicator_reset("roll")
    await _drain()

    assert _fields(_only_row(writer)) == {
        "at": _T0,
        "instrument": "ES",
        "severity": "INFO",
        "rule": "indicator.reset",
        "value": None,
    }


async def test_a_slow_pipeline_records_its_duration(monkeypatch):
    monkeypatch.setattr("booksmart.monitoring.service._PIPELINE_DURATION_WARN_MS", 5000.0)
    writer = _Writer()
    service, _ = _service(writer)

    service.report_pipeline_duration_ms(6000.0, breakdown="insert_ms=5500", now=_T0)
    await _drain()

    assert _fields(_only_row(writer)) == {
        "at": _T0,
        "instrument": "ES",
        "severity": "WARNING",
        "rule": "options.pipeline_duration_ms",
        "value": 6000.0,
    }


async def test_a_failing_write_is_logged_and_the_alert_still_goes_out():
    writer = _Writer(fail=True)
    service, bot = _service(writer)

    with patch(_SERVICE_LOGGER) as log:
        await _fire_feed_age_warning(service)

    assert len(writer.attempts) == 1, f"expected one write attempt, got {writer.attempts!r}"
    assert bot.broadcast_monitoring.await_count == 1
    logged = [call.args[0] for call in log.exception.call_args_list]
    assert "monitoring.alert_record_failed" in logged


async def test_a_failed_send_still_leaves_its_row():
    writer = _Writer()
    service, bot = _service(writer)
    bot.broadcast_monitoring.side_effect = RuntimeError("telegram down")

    service.notify_indicator_reset("reconnect")
    await _drain()

    assert _only_row(writer)["rule"] == "indicator.reset"


async def test_without_a_writer_the_alert_goes_out_and_nothing_is_logged():
    service, bot = _service(None)

    with patch(_SERVICE_LOGGER) as log:
        await _fire_feed_age_warning(service)

    assert bot.broadcast_monitoring.await_count == 1
    assert [call.args[0] for call in log.exception.call_args_list] == []


async def test_the_recorder_writes_the_row_to_monitoring_alerts():
    factory = _SessionFactory()
    writer = BatchWriter(factory, SimpleNamespace())
    service, _ = _service(writer)

    await _fire_feed_age_warning(service)
    await writer.flush_once()

    assert (writer.rows_written, writer.write_errors) == (1, 0)
    assert [stmt.table.name for stmt in factory.session.executed] == ["monitoring_alerts"]
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md R`
   - Expect: `OP R.1 CREATE tests/test_monitoring_alert_write.py`, then `APPLY R ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=line`
   - Expect `9 failed, 1 passed`, then `CHECK pytest exit=1`. The nine `FAILED` lines, and no others:
     - `FAILED tests/test_monitoring_alert_write.py::test_a_threshold_alert_records_its_rule_reading_and_cycle_time`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_row_keeps_the_alert_text_not_the_rendered_message`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_row_fills_every_column_but_the_key`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_reconnect_storm_records_the_window_count`
     - `FAILED tests/test_monitoring_alert_write.py::test_an_indicator_reset_records_no_reading`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_slow_pipeline_records_its_duration`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_failing_write_is_logged_and_the_alert_still_goes_out`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_failed_send_still_leaves_its_row`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_recorder_writes_the_row_to_monitoring_alerts`
   - The reasons, in the `E` lines: seven say `AssertionError: expected one monitoring_alerts row,
     got []`; the failing-write test says `AssertionError: expected one write attempt, got []`; and
     the recorder test says `assert (0, 0) == (1, 0)`. Nothing writes a row yet. The one that passes
     is `test_without_a_writer_the_alert_goes_out_and_nothing_is_logged`, because a service with no
     writer already sends and logs nothing.
   - The output also holds captured log lines, among them `monitoring.alert_send_failed` with a
     long boxed traceback ending `RuntimeError: telegram down`. That is the failed-send test's own
     planted fault, logged as the code already does; it isn't a problem.
3. `node tasks/tower-plan/check.mjs ruff tests/test_monitoring_alert_write.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U13-alert-write.md R`
   - Expect: `STAGED A	tests/test_monitoring_alert_write.py`; the commit hook's `All checks
     passed!`; git's own `[<branch> <sha>] test(monitoring): ...` summary with `1 file changed, 224
     insertions(+)` and `create mode 100644 tests/test_monitoring_alert_write.py`; then `COMMIT R ok
     sha=<sha> files=1`.

#### R COMMIT

```message
test(monitoring): pin one stored row per monitoring alert

TD9 item 3 gives each monitoring alert that fires a stored row in
monitoring_alerts, for Tower's MONITOR page. New tests fire an alert
on each of the four paths, the threshold rules, the reconnect rate,
the indicator reset and the slow pipeline, and pin the row's time,
product, severity, rule and reading. The row keeps the alert's own
text and fills every column but the key. A failed write is logged and
the alert still goes out, a failed send still leaves its row, and a
service with no writer sends and logs nothing. The real recorder
writes the row to monitoring_alerts. Red: nothing writes it yet.

Step R of U13 in tasks/tower-plan.md.
```

---

## Step G (green): queue the row, and teach the recorder the table

#### G.1 EDIT `src/booksmart/monitoring/service.py`

```find
        rendered = format_monitoring_alert(
            severity, text, instrument=_active_product_id()
        )
        await self._bot.broadcast_monitoring(rendered, severity=severity)

    async def _deliver_alert(
```

```replace
        rendered = format_monitoring_alert(
            severity, text, instrument=_active_product_id()
        )
        self._record_alert(severity, text, rule=rule, value=value, at=at)
        await self._bot.broadcast_monitoring(rendered, severity=severity)

    def _record_alert(
        self, severity: str, text: str, *, rule: str, value: float | None, at: datetime
    ) -> None:
        # Queued, never awaited: a slow database must not hold the alert back.
        if self._batch_writer is None:
            return
        try:
            self._batch_writer.add(
                "monitoring_alerts",
                {
                    "at": at,
                    "instrument": self._instrument,
                    "severity": severity,
                    "rule": rule,
                    "value": value,
                    "message": text,
                },
            )
        except Exception:
            logger.exception("monitoring.alert_record_failed", rule=rule)

    async def _deliver_alert(
```

#### G.2 EDIT `src/booksmart/recorder/batch_writer.py`

```find
    MbpSnapshotModel,
    OptionsTradeModel,
```

```replace
    MbpSnapshotModel,
    MonitoringAlertModel,
    OptionsTradeModel,
```

#### G.3 EDIT `src/booksmart/recorder/batch_writer.py`

```find
    "regime_transitions": BdRegimeTransitionModel,
}
```

```replace
    "regime_transitions": BdRegimeTransitionModel,
    "monitoring_alerts": MonitoringAlertModel,
}
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md G`
   - Expect `OP G.1 EDIT src/booksmart/monitoring/service.py`, `OP G.2 EDIT
     src/booksmart/recorder/batch_writer.py` and `OP G.3 EDIT src/booksmart/recorder/batch_writer.py`,
     then `APPLY G ok ops=3 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring.py --tb=line`
   - Expect `116 passed`, then `CHECK pytest exit=0`: the new file's ten and the 106 that
     `tests/test_monitoring.py` had.
3. `node tasks/tower-plan/check.mjs ruff src/booksmart/monitoring/service.py src/booksmart/recorder/batch_writer.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U13-alert-write.md G`
   - Expect `STAGED M	src/booksmart/monitoring/service.py` and `STAGED M
     src/booksmart/recorder/batch_writer.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] feat(monitoring): ...` summary with `2 files changed, 24 insertions(+)`; then
     `COMMIT G ok sha=<sha> files=2`.

#### G COMMIT

```message
feat(monitoring): store each monitoring alert that fires

_send_monitoring_alert queues one monitoring_alerts row after it
renders the alert and before it sends it: the time the rule fired,
the product root, the severity, the rule, the reading where there is
one, and the alert's own text. The row goes on the recorder's writer,
whose add never waits on the database, so the alert is never held
back; a failed add is logged as monitoring.alert_record_failed and
the send goes ahead, and a failed send still leaves its row. A
service with no writer skips the row. The recorder learns the table.

Step G of U13 in tasks/tower-plan.md.
```

---

## Step M (mutation): every guard P and G added must be caught

Fourteen mutants, each one small wrong version of P's or G's code. Each runs as four commands: apply
the mutant, run the tests (they **must fail**, with exactly the `FAILED` lines named), apply the
revert, and check the tree is clean. Nothing in step M is committed.

- If a mutant's test command ends `CHECK pytest exit=0`, the mutant **survived**. STOP there: don't
  apply its revert, leave the tree as it is, and report the mutant id and the whole output.
- The `FAILED` lines must be exactly the ones named, no more and no fewer. Any difference is a STOP,
  as U00 says; don't apply the revert in that case either.
- `CHECK clean exit=0 lines=0` after each revert means the files are back to commit G, byte for
  byte. Any other `lines=` count is a STOP.

### Mutant M1: no row is written

#### M1.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(severity, text, rule=rule, value=value, at=at)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

```replace
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

#### M1R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

```replace
        self._record_alert(severity, text, rule=rule, value=value, at=at)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

### Run mutant M1

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M1`
   - Expect: `OP M1.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M1 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `9 failed, 1 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines:
     - `FAILED tests/test_monitoring_alert_write.py::test_a_threshold_alert_records_its_rule_reading_and_cycle_time`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_row_keeps_the_alert_text_not_the_rendered_message`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_row_fills_every_column_but_the_key`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_reconnect_storm_records_the_window_count`
     - `FAILED tests/test_monitoring_alert_write.py::test_an_indicator_reset_records_no_reading`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_slow_pipeline_records_its_duration`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_failing_write_is_logged_and_the_alert_still_goes_out`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_failed_send_still_leaves_its_row`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_recorder_writes_the_row_to_monitoring_alerts`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M1R`
   - Expect: `OP M1R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M1R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M2: the row is written after the send

#### M2.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(severity, text, rule=rule, value=value, at=at)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

```replace
        await self._bot.broadcast_monitoring(rendered, severity=severity)
        self._record_alert(severity, text, rule=rule, value=value, at=at)
```

#### M2R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        await self._bot.broadcast_monitoring(rendered, severity=severity)
        self._record_alert(severity, text, rule=rule, value=value, at=at)
```

```replace
        self._record_alert(severity, text, rule=rule, value=value, at=at)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

### Run mutant M2

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M2`
   - Expect: `OP M2.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M2 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line (the
     send raised before the row was queued):
     - `FAILED tests/test_monitoring_alert_write.py::test_a_failed_send_still_leaves_its_row`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M2R`
   - Expect: `OP M2R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M2R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M3: a failed write escapes into the alert

#### M3.1 EDIT `src/booksmart/monitoring/service.py`

```find
        except Exception:
            logger.exception("monitoring.alert_record_failed", rule=rule)
```

```replace
        except KeyError:
            logger.exception("monitoring.alert_record_failed", rule=rule)
```

#### M3R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        except KeyError:
            logger.exception("monitoring.alert_record_failed", rule=rule)
```

```replace
        except Exception:
            logger.exception("monitoring.alert_record_failed", rule=rule)
```

### Run mutant M3

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M3`
   - Expect: `OP M3.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M3 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line (the
     writer's error now stops the alert):
     - `FAILED tests/test_monitoring_alert_write.py::test_a_failing_write_is_logged_and_the_alert_still_goes_out`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M3R`
   - Expect: `OP M3R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M3R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M4: the threshold row names the metric, not the rule

#### M4.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    severity, message, rule=state_key, value=value, at=now
```

```replace
                    severity, message, rule=key, value=value, at=now
```

#### M4R.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    severity, message, rule=key, value=value, at=now
```

```replace
                    severity, message, rule=state_key, value=value, at=now
```

### Run mutant M4

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M4`
   - Expect: `OP M4.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M4 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line (the
     two feed-age rules would share one name):
     - `FAILED tests/test_monitoring_alert_write.py::test_a_threshold_alert_records_its_rule_reading_and_cycle_time`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M4R`
   - Expect: `OP M4R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M4R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M5: the reconnect row loses its count

#### M5.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=float(len(self._reconnect_window)),
```

```replace
            value=None,
```

#### M5R.1 EDIT `src/booksmart/monitoring/service.py`

```find
            rule="feed.reconnect_rate",
            value=None,
```

```replace
            rule="feed.reconnect_rate",
            value=float(len(self._reconnect_window)),
```

### Run mutant M5

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M5`
   - Expect: `OP M5.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M5 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alert_write.py::test_a_reconnect_storm_records_the_window_count`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M5R`
   - Expect: `OP M5R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M5R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M6: the threshold row takes the wall clock, not the cycle's

#### M6.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    severity, message, rule=state_key, value=value, at=now
```

```replace
                    severity, message, rule=state_key, value=value, at=datetime.now(timezone.utc)
```

#### M6R.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    severity, message, rule=state_key, value=value, at=datetime.now(timezone.utc)
```

```replace
                    severity, message, rule=state_key, value=value, at=now
```

### Run mutant M6

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M6`
   - Expect: `OP M6.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M6 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alert_write.py::test_a_threshold_alert_records_its_rule_reading_and_cycle_time`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M6R`
   - Expect: `OP M6R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M6R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M7: the row takes the product from the global, not the service

#### M7.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    "instrument": self._instrument,
```

```replace
                    "instrument": _active_product_id(),
```

#### M7R.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    "instrument": _active_product_id(),
```

```replace
                    "instrument": self._instrument,
```

### Run mutant M7

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M7`
   - Expect: `OP M7.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M7 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `4 failed, 6 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines (the
     tests' default product is GC, and each service here was built for ES):
     - `FAILED tests/test_monitoring_alert_write.py::test_a_threshold_alert_records_its_rule_reading_and_cycle_time`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_reconnect_storm_records_the_window_count`
     - `FAILED tests/test_monitoring_alert_write.py::test_an_indicator_reset_records_no_reading`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_slow_pipeline_records_its_duration`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M7R`
   - Expect: `OP M7R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M7R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M8: the row stores the rendered Telegram message

#### M8.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(severity, text, rule=rule, value=value, at=at)
```

```replace
        self._record_alert(severity, rendered.text, rule=rule, value=value, at=at)
```

#### M8R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(severity, rendered.text, rule=rule, value=value, at=at)
```

```replace
        self._record_alert(severity, text, rule=rule, value=value, at=at)
```

### Run mutant M8

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M8`
   - Expect: `OP M8.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M8 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alert_write.py::test_the_row_keeps_the_alert_text_not_the_rendered_message`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M8R`
   - Expect: `OP M8R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M8R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M9: the recorder doesn't know the table

#### M9.1 EDIT `src/booksmart/recorder/batch_writer.py`

```find
    "regime_transitions": BdRegimeTransitionModel,
    "monitoring_alerts": MonitoringAlertModel,
}
```

```replace
    "regime_transitions": BdRegimeTransitionModel,
}
```

#### M9R.1 EDIT `src/booksmart/recorder/batch_writer.py`

```find
    "regime_transitions": BdRegimeTransitionModel,
}
```

```replace
    "regime_transitions": BdRegimeTransitionModel,
    "monitoring_alerts": MonitoringAlertModel,
}
```

### Run mutant M9

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M9`
   - Expect: `OP M9.1 EDIT src/booksmart/recorder/batch_writer.py`, then `APPLY M9 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line (the
     flush retries for under a second, then counts a write error):
     - `FAILED tests/test_monitoring_alert_write.py::test_the_recorder_writes_the_row_to_monitoring_alerts`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M9R`
   - Expect: `OP M9R.1 EDIT src/booksmart/recorder/batch_writer.py`, then `APPLY M9R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M10: a service with no writer tries to write

#### M10.1 EDIT `src/booksmart/monitoring/service.py`

```find
        # Queued, never awaited: a slow database must not hold the alert back.
        if self._batch_writer is None:
            return
```

```replace
        # Queued, never awaited: a slow database must not hold the alert back.
```

#### M10R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        # Queued, never awaited: a slow database must not hold the alert back.
```

```replace
        # Queued, never awaited: a slow database must not hold the alert back.
        if self._batch_writer is None:
            return
```

### Run mutant M10

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M10`
   - Expect: `OP M10.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M10 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line (every
     alert from a service with no writer would log a failure):
     - `FAILED tests/test_monitoring_alert_write.py::test_without_a_writer_the_alert_goes_out_and_nothing_is_logged`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M10R`
   - Expect: `OP M10R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M10R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M11: every row says WARNING

#### M11.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    "severity": severity,
```

```replace
                    "severity": "WARNING",
```

#### M11R.1 EDIT `src/booksmart/monitoring/service.py`

```find
                    "severity": "WARNING",
```

```replace
                    "severity": severity,
```

### Run mutant M11

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M11`
   - Expect: `OP M11.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M11 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line (the
     reset is the one INFO alert):
     - `FAILED tests/test_monitoring_alert_write.py::test_an_indicator_reset_records_no_reading`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M11R`
   - Expect: `OP M11R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M11R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M12: the pipeline row loses its duration

#### M12.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=float(duration_ms),
```

```replace
            value=None,
```

#### M12R.1 EDIT `src/booksmart/monitoring/service.py`

```find
            rule="options.pipeline_duration_ms",
            value=None,
```

```replace
            rule="options.pipeline_duration_ms",
            value=float(duration_ms),
```

### Run mutant M12

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M12`
   - Expect: `OP M12.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M12 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alert_write.py::test_a_slow_pipeline_records_its_duration`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M12R`
   - Expect: `OP M12R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M12R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M13: the reconnect row takes the wall clock

#### M13.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=float(len(self._reconnect_window)),
            at=now,
```

```replace
            value=float(len(self._reconnect_window)),
            at=datetime.now(timezone.utc),
```

#### M13R.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=float(len(self._reconnect_window)),
            at=datetime.now(timezone.utc),
```

```replace
            value=float(len(self._reconnect_window)),
            at=now,
```

### Run mutant M13

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M13`
   - Expect: `OP M13.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M13 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alert_write.py::test_a_reconnect_storm_records_the_window_count`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M13R`
   - Expect: `OP M13R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M13R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M14: the pipeline row takes the wall clock

#### M14.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=float(duration_ms),
            at=now,
```

```replace
            value=float(duration_ms),
            at=datetime.now(timezone.utc),
```

#### M14R.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=float(duration_ms),
            at=datetime.now(timezone.utc),
```

```replace
            value=float(duration_ms),
            at=now,
```

### Run mutant M14

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M14`
   - Expect: `OP M14.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M14 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py --tb=no`
   - Expect `1 failed, 9 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/test_monitoring_alert_write.py::test_a_slow_pipeline_records_its_duration`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U13-alert-write.md M14R`
   - Expect: `OP M14R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M14R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

When M14's clean check prints `lines=0`, the unit is done; report as U00 says.

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U13's worktree, `<base>` the sha it
was cut from (U12's last commit on `tower/integration`), and `<main>` the main tree. `<P>`, `<R>`
and `<G>` are the unit's three commits. Times are the dry run's on scratch (`tasks/tower-plan.md`,
W143). U13 is a high-risk unit: a persistence write on the alert path (unit map, RK5).

**Before dispatch:**

1. **G3 is open: TO12 has been ruled.** If it hasn't, STOP (CONTRACT, G3). It was ruled as
   recommended on 2026-09-26 (`tasks/operator-rulings.md` at `cf75f408`, PR280), so this gate is
   satisfied; PR177's "it hadn't" expired that day.
2. U13 chains on U12, so `tower/integration` holds U12's two commits: `git log --oneline -2
   tower/integration` prints `<G> feat(monitoring): add the monitoring alert table` and `<R>
   test(monitoring): pin the monitoring alert table`, in that order.
3. **The protocol's step 1 without `npm ci`, and no step 2.** U13 runs no frontend command: in a new
   worktree with no `frontend/node_modules` and no bytecode under `src/` or `tests/`, the whole unit
   ran from the final brief, every command as the brief names. The slowest command was P's pytest
   at 10,238 ms, then G's at 9,993 ms; each mutant's pytest took 3,232 to 4,362 ms, and the three
   commits' hooks passed in 1,065 to 1,429 ms. In the shell that launches Cline,
   `[bool]$env:BOOKSMART_PROFILE` and `[bool]$env:RITHMIC_ROOT_SYMBOL` both print `False`: M7 is
   killed only when the tests' default product is GC (PR240), and either variable could change it,
   which makes M7 survive and stops the unit.
4. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

5. `git -C <path> log --oneline <base>..HEAD` prints three lines: `<G> feat(monitoring): store each
   monitoring alert that fires`, `<R> test(monitoring): pin one stored row per monitoring alert`
   and `<P> refactor(monitoring): thread alert details through to the send`.
6. **P holds the threading, R the tests, G the write and the table.** `git -C <path> show
   --name-only --format= <P>` prints exactly `src/booksmart/monitoring/service.py` and
   `tests/test_monitoring.py`. The same for `<R>` prints exactly
   `tests/test_monitoring_alert_write.py`, and for `<G>` exactly
   `src/booksmart/monitoring/service.py` and `src/booksmart/recorder/batch_writer.py`.
7. **Four paths change, none under `frontend/` and none Markdown.** These print `4`, then nothing,
   then nothing, then the four paths (the control, which shows the pathspecs read the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   git -C <path> diff --name-only <base>..HEAD -- frontend
   git -C <path> diff --name-only <base>..HEAD -- '*.md'
   git -C <path> diff --name-only <base>..HEAD -- '*.py'
   ```
   So the protocol's frontend gates are skipped (protocol step 5, as U06 did), and there is no Vale
   comparison.
8. **P changed nothing, R was red for the stated reason, and G turned it green.** The report's
   output for Run step P, command 2, shows `106 passed`. For Run step R, command 2 shows the nine
   `FAILED` lines and `9 failed, 1 passed`, with the messages the brief names. For Run step G,
   command 2 shows `116 passed`. A different count or message goes back to the planner.
9. **Every mutant was killed and reverted.** For each of M1 to M14 the report shows `CHECK pytest
   exit=1` with exactly the `FAILED` lines the brief names, then `CHECK clean exit=0 lines=0` after
   its revert. Then `git -C <path> status --porcelain --untracked-files=no` prints nothing and `git
   -C <path> rev-parse HEAD` is `<G>`. A mutant reported as surviving, a missing mutant, or a
   different `FAILED` set stops the unit and goes back to the planner (RK5).
10. **Only P deletes, and only what it replaced.** `git -C <path> diff --numstat <base> <P>` prints
    `35 8 src/booksmart/monitoring/service.py` and `7 1 tests/test_monitoring.py`; `git -C <path>
    diff --numstat <P> <R>` prints `224 0 tests/test_monitoring_alert_write.py`; and `git -C <path>
    diff --numstat <R> <G>` prints `22 0 src/booksmart/monitoring/service.py` and `2 0
    src/booksmart/recorder/batch_writer.py`. P's one test deletion is the ACT line, which `git -C
    <path> diff <base> <P> -- tests/test_monitoring.py` shows as `-        await
    svc._deliver_alert("Feed reconnect rate high", severity="CRITICAL")`, followed by the seven `+`
    lines of the same call with `rule`, `value` and `at`; the two asserts after it don't move. Any
    other deletion goes back to the planner.
11. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8453 passed, 2 skipped, 26
    deselected` (251,239 ms; U12's run was 8443, and U13 adds the new file's ten), and `python -m
    ruff check --no-cache src scripts tests` prints `All checks passed!` (462 ms). The count is
    scratch's. On `tower/integration` it is the plan's protocol step 5 (PD123): no `failed` or
    `error`, and `passed` the last recorded run's plus 10.

**At batch 2's deploy** (U12's gates 14 and 15 first: the table must exist before a product starts
the new image, PR230):

12. After `scripts/deploy.ps1` has recreated the products, from `<main>` in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.monitoring.service import MonitoringService; from booksmart.recorder.batch_writer import _TABLES; print(hasattr(MonitoringService, '_record_alert'), 'monitoring_alerts' in _TABLES)"
    ```
    prints `True True`. Before the deploy the same import prints `False False`, so the printed line
    is the new image's. Both ends were measured without touching a running container: against the
    image built at 2026-09-25T16:34:55Z, in a throwaway `docker run --rm --entrypoint python
    booksmart-booksmart -c "..."`, it printed `False False` in 1,504 ms, and on scratch at
    `c30bc86` it printed `True True`.
13. **Every alert that fired left a row.** Once each product has logged an alert since the deploy,
    and by the end of the first full trading session after it at the latest (each product fired 16
    to 20 alerts in ten hours, PR194 as corrected), from `<main>` in PowerShell, the captures first
    and the query second:
    ```powershell
    foreach ($s in 'booksmart', 'booksmart-es', 'booksmart-nq') {
      $f = "$env:TEMP\u13-gate-$s.txt"
      cmd /c "docker compose --env-file .env.prod -p booksmart logs --no-color $s > `"$f`" 2>&1"
      $n = foreach ($k in 'monitoring.alert_fired', 'monitoring.reconnect_rate_alert', 'monitoring.indicator_reset', 'monitoring.pipeline_duration_alert', 'monitoring.alert_no_loop', 'monitoring.alert_schedule_failed', 'recorder.batch_write_failed table=monitoring_alerts', 'monitoring.alert_record_failed') { @(Select-String -LiteralPath $f -SimpleMatch $k).Count }
      $last = Select-String -LiteralPath $f -Pattern '"timestamp": "([^"]+)"' | Select-Object -Last 1
      $age = if ($last) { [int]((Get-Date).ToUniversalTime() - [DateTimeOffset]::Parse($last.Matches[0].Groups[1].Value).UtcDateTime).TotalSeconds } else { 'none' }
      "$s newest_age_s=$age alerts=$($n[0] + $n[1] + $n[2] + $n[3] - $n[4] - $n[5]) write_failed=$($n[6]) record_failed=$($n[7])"
    }
    docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -At -c "select instrument, count(*) from monitoring_alerts group by instrument order by instrument;"
    ```
    Pass: each `newest_age_s=` is a number no greater than 360, so the capture reaches the present
    (the stale-capture trap in AGENTS.md); `write_failed=0` and `record_failed=0` for all three; and
    the query's count for `GC`, `ES` and `NQ` is at least the `alerts=` of `booksmart`,
    `booksmart-es` and `booksmart-nq` respectively. The age is the newest line that carries a
    stamp, measured against the host's UTC clock by the block itself; at a quiet hour that line is
    the scheduler's job, and the widest gap between two stamped lines in 16 hours of the three
    products' logs was 300 s, so 360 leaves a minute. An age over 360 on a product that is running
    means the capture is stale or the container's clock has drifted from the host's: compare
    `docker compose --env-file .env.prod -p booksmart exec -T booksmart date -u` with the host's
    UTC clock before anything else. Each alert path logs its own line when it fires, and its row is
    queued first, so rows can outnumber the log lines (a failed send, a log rotated away) but never
    fall short. `alerts=` leaves out the lines of a `_safe_alert` that couldn't schedule its send
    (`monitoring.alert_no_loop`, `monitoring.alert_schedule_failed`), because the site logs its own
    line afterwards and no row was queued. A row reaches the table at the writer's next flush,
    within a second plus 0.75 s of retries (PR227), so if a count is short, run the query once more;
    a count still short is a lost row, and it goes to `diagnose` before the batch's `Dnnn` row is
    written. A product whose `alerts=` is 0 may have no row, and that isn't a fault. The capture
    method was measured on the live products at 04:00Z on 2026-09-26, in 206 to 252 ms each, with
    the newest stamp 04:00:38Z on all three: alerts 20 (GC), 17 (ES) and 16 (NQ), no
    `alert_no_loop` or `alert_schedule_failed` line, and the recorder's failure line for other
    tables, `recorder.batch_write_failed table=bbo_quotes rows=104`, in the capture as that literal
    text 5, 5 and 6 times. Its first text read the stamp from the capture's last line, which prints
    `none` when that line carries no stamp (a planted non-JSON last line showed it), and left the
    age to the reader; both were corrected on 2026-09-26 at 18:08Z (`tasks/tower-plan.md`, W145),
    when this block ran verbatim with the whole stack stopped since 08:31Z: `newest_age_s=` 34600,
    34599 and 34602, a fail, as it must be; alerts 20, 17 and 16 with `write_failed=0
    record_failed=0`; then `service "timescaledb" is not running` and exit 1, in 1,915 ms.
14. Batch 2's `Dnnn` row for P6 (protocol, batch end) names U13's change: each monitoring alert that
    fires, on the threshold, reconnect-rate, indicator-reset and slow-pipeline paths, queues one
    `monitoring_alerts` row on the recorder's writer before it is sent, with the time the rule fired,
    the product, the severity, the rule, the reading and the alert's text. A failed queue is logged
    and the alert still goes out. Nothing reads the table until U14.
