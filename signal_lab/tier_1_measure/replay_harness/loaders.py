"""Load signal-attempt rows from ``booksmart_data`` for offline replay.

Reads the ``booksmart_data.signal_attempts`` / ``booksmart_data.brief_failures``
tables over a read-only SQLAlchemy engine (the ``booksmart_ro`` Postgres role;
see ``scripts/sql/booksmart_ro.sql``). Reuses
``booksmart.signals.attempts.decompress_context`` for gzip decode.

The first argument is a connection *target*: a SQLAlchemy URL (used verbatim),
a bare filesystem path (opened as a local SQLite copy — the offline / test
backend), or ``None`` (resolved from ``$BOOKSMART_RO_URL``, then ``$DATABASE_URL``
swapped to the sync ``psycopg2`` driver). On Postgres the ``booksmart_ro`` role
enforces read-only; the SQLite path only ever issues SELECTs.
"""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Connection

from booksmart.signals.attempts import decompress_context

_DEFAULT_RO_URL = "postgresql+psycopg2://booksmart_ro@localhost:5432/booksmart"


def _resolve_url(target: str | None) -> str:
    """Resolve a SQLAlchemy URL for the read-only ``booksmart_data`` store."""
    if target:
        if "://" in target:
            return target
        # Bare filesystem path -> local SQLite copy (offline harness / tests).
        return f"sqlite:///{target}"
    env = os.environ.get("BOOKSMART_RO_URL")
    if env:
        return env
    dsn = os.environ.get("DATABASE_URL", "")
    if dsn:
        return dsn.replace("+asyncpg", "+psycopg2")
    return _DEFAULT_RO_URL


def _connect_readonly(target: str | None = None) -> Connection:
    """Open a read-only SQLAlchemy Connection to the ``booksmart_data`` store."""
    return create_engine(_resolve_url(target)).connect()


def _bd(conn: Connection, table: str) -> str:
    """Schema-qualify a ``booksmart_data`` table (folded to default on SQLite)."""
    return table if conn.dialect.name == "sqlite" else f"booksmart_data.{table}"


def load_attempts(
    db_path: str | None,
    *,
    since: datetime | None = None,
    until: datetime | None = None,
    limit: int = 500,
) -> list[dict[str, Any]]:
    """Load attempt rows with decompressed context payloads.

    Returns a list of dicts, each containing the attempt metadata plus a
    ``context`` key holding the decompressed dict (or ``None``).
    """
    now = datetime.now(timezone.utc)
    since_ts = (since or datetime(2000, 1, 1, tzinfo=timezone.utc)).isoformat()
    until_ts = (until or now).isoformat()

    conn = _connect_readonly(db_path)
    try:
        rows = conn.execute(
            text(
                f"""
                SELECT id, created_at, instrument, killzone, outcome,
                       signal_type, confidence, failed_gate, veto_reason,
                       error_class, macro_provider, macro_model,
                       micro_provider, micro_model, latency_ms,
                       context_payload
                FROM {_bd(conn, "signal_attempts")}
                WHERE created_at >= :since AND created_at <= :until
                ORDER BY created_at ASC
                LIMIT :limit
                """
            ),
            {"since": since_ts, "until": until_ts, "limit": max(1, limit)},
        ).mappings().all()
    finally:
        conn.close()

    results: list[dict[str, Any]] = []
    for row in rows:
        rec = dict(row)
        payload = rec.pop("context_payload", None)
        rec["context"] = decompress_context(payload)
        results.append(rec)

    return results


def load_brief_failures(
    db_path: str,
    *,
    since: datetime | None = None,
    until: datetime | None = None,
    killzone: str | None = None,
    failure_source: str | None = None,
    limit: int = 200,
) -> list[dict[str, Any]]:
    """Load brief failure rows from the ``brief_failures`` table.

    Returns a list of plain dicts ordered most-recent-first.  Useful for
    Phase 2 analysis scripts and the replay harness audit reports.
    """
    now = datetime.now(timezone.utc)
    since_ts = (since or datetime(2000, 1, 1, tzinfo=timezone.utc)).isoformat()
    until_ts = (until or now).isoformat()

    conn = _connect_readonly(db_path)
    try:
        base_sql = f"""
            SELECT id, created_at, killzone, failure_source, trigger_source,
                   failure_reason, error_class, error_message,
                   provider_attempted, chain_length, is_macro_stage
            FROM {_bd(conn, "brief_failures")}
            WHERE created_at >= :since AND created_at <= :until
        """
        params: dict[str, Any] = {"since": since_ts, "until": until_ts}

        if killzone is not None:
            base_sql += " AND killzone = :killzone"
            params["killzone"] = killzone
        if failure_source is not None:
            base_sql += " AND failure_source = :failure_source"
            params["failure_source"] = failure_source

        base_sql += " ORDER BY created_at DESC LIMIT :limit"
        params["limit"] = max(1, limit)

        rows = conn.execute(text(base_sql), params).mappings().all()
    finally:
        conn.close()

    return [dict(row) for row in rows]
