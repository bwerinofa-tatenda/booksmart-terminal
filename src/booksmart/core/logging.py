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

    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=foreign_pre_chain,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    # Console handler (stderr)
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)

    # File handler (rotating, JSON format for machine parsing)
    json_formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=foreign_pre_chain,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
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
