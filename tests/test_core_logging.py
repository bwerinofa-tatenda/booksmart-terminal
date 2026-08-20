"""Regression tests for core.logging.

Records emitted through stdlib ``logging.getLogger()`` must carry the same
timestamp/level/logger context as native structlog records. 75 of the 77
logging modules in ``src/`` use the stdlib logger, so when the shared
processors are not applied to foreign records the overwhelming majority of the
log file renders as an undateable ``{"event": ...}``.
"""

from __future__ import annotations

import json
import logging

import pytest
import structlog

from booksmart.core.logging import setup_logging

# setup_logging() also pins these to WARNING; restoring root alone would leave
# them clamped for every test that runs after this module.
_THIRD_PARTY_LOGGERS = ("httpx", "httpcore", "asyncio", "sqlalchemy.engine")


@pytest.fixture
def isolated_logging():
    """Save and restore global logging + structlog state around setup_logging()."""
    root = logging.getLogger()
    saved_handlers = list(root.handlers)
    saved_level = root.level
    saved_config = structlog.get_config()
    saved_third_party = {n: logging.getLogger(n).level for n in _THIRD_PARTY_LOGGERS}
    root.handlers = []
    try:
        yield
    finally:
        for handler in list(root.handlers):
            handler.close()
        root.handlers = saved_handlers
        root.setLevel(saved_level)
        for name, level in saved_third_party.items():
            logging.getLogger(name).setLevel(level)
        structlog.configure(**saved_config)


def _records(log_dir, event_name):
    """Parse the JSON log file and return the record for ``event_name``."""
    for handler in logging.getLogger().handlers:
        handler.flush()
    text = (log_dir / "booksmart.log").read_text(encoding="utf-8")
    parsed = [json.loads(line) for line in text.splitlines() if line.strip()]
    matching = [r for r in parsed if r.get("event") == event_name]
    assert matching, f"{event_name!r} not found in {len(parsed)} records"
    return matching[0]


def test_stdlib_records_carry_timestamp_level_and_logger(tmp_path, isolated_logging):
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    logging.getLogger("booksmart.some.module").info("stdlib_event")

    record = _records(tmp_path, "stdlib_event")
    assert record["timestamp"].endswith("Z")
    assert record["level"] == "info"
    assert record["logger"] == "booksmart.some.module"


def test_third_party_records_are_dateable(tmp_path, isolated_logging):
    """APScheduler's job lines were the single largest bare-record source."""
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    logging.getLogger("apscheduler.executors.default").warning("third_party_event")

    record = _records(tmp_path, "third_party_event")
    assert record["timestamp"].endswith("Z")
    assert record["level"] == "warning"
    assert record["logger"] == "apscheduler.executors.default"


def test_structlog_records_keep_their_context(tmp_path, isolated_logging):
    """The native path must not regress: bound key/values survive alongside the stamps."""
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    structlog.get_logger("booksmart.native").info("structlog_event", feed_mode="nats")

    record = _records(tmp_path, "structlog_event")
    assert record["timestamp"].endswith("Z")
    assert record["level"] == "info"
    assert record["feed_mode"] == "nats"


def test_stdlib_extra_payload_reaches_the_record(tmp_path, isolated_logging):
    """``extra={...}`` on a stdlib logger must survive into the rendered record.

    Found while answering #118. ``main.log_large_trade_observability`` fires every
    60s on all three products carrying nine diagnostic fields in ``extra`` --
    including ``queue_overflow_drops``, the only count of events the 50k indicator
    buffer discarded. Every one of them was dropped by the formatter, so the line
    rendered as a bare event name and the counter existed nowhere an operator
    could read it. The values below are arbitrary literals, not anything the
    production code computes.
    """
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    logging.getLogger("booksmart.main").info(
        "large_trade.pipeline_observability",
        extra={"queue_overflow_drops": 41, "tracker_trades_seen": 9137},
    )

    record = _records(tmp_path, "large_trade.pipeline_observability")
    assert record["queue_overflow_drops"] == 41
    assert record["tracker_trades_seen"] == 9137


def test_stdlib_exc_info_renders_the_traceback(tmp_path, isolated_logging):
    """``exc_info=True`` must put the traceback in the record, not a bare flag.

    Found while diagnosing D299. ``monitoring.db_metric_failed`` fired every 35
    seconds carrying ``"exc_info": true`` and no traceback anywhere, so a fatal
    AttributeError read as a warning with no cause and the defect had to be
    reconstructed from which OTHER log events did not fire. 133 call sites
    across 31 files in ``src/`` pass ``exc_info=True`` and every one of them
    rendered this way, because no ``format_exc_info`` sits in front of the JSON
    renderer.
    """
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    try:
        raise ValueError("the stdlib cause")
    except ValueError:
        logging.getLogger("booksmart.some.module").warning("stdlib_boom", exc_info=True)

    record = _records(tmp_path, "stdlib_boom")
    assert "exception" in record, f"no traceback rendered; keys were {sorted(record)}"
    assert "ValueError: the stdlib cause" in record["exception"]
    assert "Traceback" in record["exception"]
    assert record.get("exc_info") is not True


def test_structlog_exc_info_renders_the_traceback(tmp_path, isolated_logging):
    """The native path carries exc_info differently and must render it too.

    ``monitoring.service`` logs through a structlog logger, so this is the arm
    that actually produced D299's blind warning. Both arms are pinned because
    ``src/`` uses both.
    """
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    try:
        raise KeyError("the native cause")
    except KeyError:
        structlog.get_logger("booksmart.native").warning("native_boom", exc_info=True)

    record = _records(tmp_path, "native_boom")
    assert "exception" in record, f"no traceback rendered; keys were {sorted(record)}"
    assert "KeyError" in record["exception"]
    assert "the native cause" in record["exception"]
    assert record.get("exc_info") is not True


def test_console_handler_also_renders_the_traceback(tmp_path, isolated_logging, capsys):
    """The stderr arm needs its own pin, and it is the arm ``docker logs`` reads.

    ``_records`` above parses the rotating FILE, which is built by a second
    ProcessorFormatter. Dropping the exception renderer from the console chain
    alone leaves both tests above green while ``docker logs`` goes back to
    printing a bare flag, which is exactly how D299 presented: the production
    evidence came off stderr, not off the file.
    """
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    try:
        raise RuntimeError("the console cause")
    except RuntimeError:
        structlog.get_logger("booksmart.console").warning("console_boom", exc_info=True)

    for handler in logging.getLogger().handlers:
        handler.flush()
    err = capsys.readouterr().err
    line = next(line for line in err.splitlines() if "console_boom" in line)
    record = json.loads(line)
    assert "exception" in record, f"no traceback on stderr; keys were {sorted(record)}"
    assert "RuntimeError: the console cause" in record["exception"]
    assert record.get("exc_info") is not True


def test_records_without_extra_gain_no_logrecord_internals(tmp_path, isolated_logging):
    """Carrying ``extra`` through must not also dump stdlib LogRecord attributes.

    The cheap way to expose ``extra`` is to copy the record's ``__dict__``, which
    would put ``msecs``, ``relativeCreated``, ``threadName`` and friends into every
    line in the file. This pins that only genuine extras come through.
    """
    setup_logging(level="INFO", fmt="json", log_dir=str(tmp_path))

    logging.getLogger("booksmart.plain").info("plain_event")

    record = _records(tmp_path, "plain_event")
    assert set(record) == {"event", "timestamp", "level", "logger"}
