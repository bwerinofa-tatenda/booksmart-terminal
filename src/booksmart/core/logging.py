"""Structured logging setup using structlog.

Configures JSON output for production and human-readable console output for development.
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

import structlog


def setup_logging(
    level: str = "INFO",
    fmt: str = "json",
    log_dir: str | None = None,
) -> None:
    """Configure structured logging for the application.

    Args:
        level: Log level string (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        fmt: Output format — ``json`` for machine-readable, ``console`` for human-readable.
        log_dir: Directory for log files.
    """
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Ensure log directory exists
    log_path = Path(log_dir) if log_dir else Path("data/logs")
    log_path.mkdir(parents=True, exist_ok=True)

    # Shared processors
    shared_processors: list = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]

    if fmt == "json":
        renderer = structlog.processors.JSONRenderer()
    else:
        renderer = structlog.dev.ConsoleRenderer(colors=sys.stderr.isatty())

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # foreign_pre_chain runs shared_processors over records from stdlib loggers.
    # Without it only structlog.get_logger() callers get timestamp/level/logger,
    # and every logging.getLogger() line renders as a bare {"event": ...}.
    #
    # ExtraAdder belongs to the foreign chain ONLY: it lifts a stdlib record's
    # extra={...} keys into the event dict, and structlog's own records have no
    # LogRecord to read. Without it those keys are computed, handed to the
    # logger and discarded — which is how `queue_overflow_drops`, the sole count
    # of events the 50k indicator buffer dropped, came to exist nowhere readable
    # (#118). It copies only genuine extras, not LogRecord internals.
    foreign_pre_chain: list = [*shared_processors, structlog.stdlib.ExtraAdder()]

    # format_exc_info replaces the exc_info key with a rendered "exception"
    # string. Without it JSONRenderer serialises the flag itself, so every
    # exc_info=True line ships as {"exc_info": true} with the traceback nowhere
    # at all - 133 call sites across 31 files in src/. That is what let D299
    # log a fatal AttributeError as a bare warning every 35 seconds.
    #
    # It belongs in this chain rather than in shared_processors because both
    # arms converge here: a stdlib record's exc_info is lifted into the event
    # dict by ProcessorFormatter itself, which happens after the pre-chain has
    # already run. And it is applied to the JSON renderer only, because
    # ConsoleRenderer formats a true-ish exc_info itself and prints it after
    # the line, which is the better development output.
    exc_processors: list = (
        [structlog.processors.format_exc_info] if fmt == "json" else []
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=foreign_pre_chain,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            *exc_processors,
            renderer,
        ],
    )

    # Console handler (stderr)
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)

    # File handler (rotating, JSON format for machine parsing). Always JSON, so
    # it always needs the exception renderer regardless of fmt.
    json_formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=foreign_pre_chain,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
    )
    file_handler = RotatingFileHandler(
        log_path / "booksmart.log",
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(json_formatter)

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(console_handler)
    root.addHandler(file_handler)
    root.setLevel(log_level)

    # Quieten noisy libraries
    for noisy in ("httpx", "httpcore", "asyncio", "sqlalchemy.engine"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
