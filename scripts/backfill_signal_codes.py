#!/usr/bin/env python3
"""One-time backfill: assign human-readable codes to existing signals.

Rewrites every persisted signal's id from the old orchestrator-counter integer
to a ``DDMMYY`` + session-abbreviation + per-session-sequence code (the same
scheme the live pipeline now emits). For each signal it:

- derives ``(source_date, session)`` from the persisted ``killzone`` column when
  present, else from ``generated_at`` (both resolved in the killzone SOURCE tz);
- assigns the next per-session sequence (in-script counter, ascending by
  ``generated_at`` so ordering is stable and reproducible);
- writes the code into both the JSON payload ``"id"`` and the ``signal_code``
  column;
- relinks every ``signal_attempts`` row that referenced the old integer id to
  the new code (``signal_attempts.signal_id`` is now TEXT).

The whole rewrite runs in ONE transaction and is idempotent: a row whose payload
``"id"`` already matches :data:`SIGNAL_CODE_RE` is skipped, so a second run is a
no-op. This is an OPERATOR script — it is NOT wired into runtime/boot.

LEGACY: already executed 2026-06-16 against the old SQLite store; retargeted at
the cutover onto ``booksmart_data`` (Postgres). It mutates, so it uses the
read-write ``DATABASE_URL`` (not the read-only ``booksmart_ro`` role). A re-run is
an idempotent no-op once every signal already carries a code.

Usage:
    python scripts/backfill_signal_codes.py            # uses $DATABASE_URL
    python scripts/backfill_signal_codes.py --database-url postgresql://...
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

ROOT = Path(__file__).parent.parent
# scripts/ are run from repo root; put src/ on the path so booksmart imports work.
sys.path.insert(0, str(ROOT / "src"))

from booksmart.signals.repository import SignalModel  # noqa: E402
from booksmart.signals.signal_code import (  # noqa: E402
    SIGNAL_CODE_RE,
    build_signal_code,
    session_abbrev,
    source_date_for,
)


def _ensure_aware(dt: datetime) -> datetime:
    """Treat a naive ``generated_at`` as UTC (SQLite drops tzinfo on read)."""
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def backfill_signal_codes(session: Session) -> dict[str, int]:
    """Assign signal codes to all signals + relink attempts. Returns a summary.

    Operates on the provided session WITHOUT committing — the caller owns the
    transaction boundary (``main`` commits on clean exit).
    """
    rows: list[SignalModel] = (
        session.query(SignalModel).order_by(SignalModel.generated_at.asc()).all()
    )

    seq_by_prefix: dict[str, int] = {}
    updated = 0
    skipped = 0
    attempts_relinked = 0

    for row in rows:
        # payload is a JSONB column on booksmart_data.signals -> already a dict.
        payload = dict(row.payload) if row.payload else {}

        old_id = payload.get("id")
        if isinstance(old_id, str) and SIGNAL_CODE_RE.match(old_id):
            # Already coded — idempotent skip (keeps a re-run a no-op).
            skipped += 1
            continue

        generated_at = _ensure_aware(row.generated_at)
        session_abbr = session_abbrev(row.killzone, None)
        # No killzone -> fall back to the wall-clock session of generated_at so
        # off-hours signals still get a sequenced OFF code.
        if not row.killzone:
            session_abbr = session_abbrev(None, _session_for(generated_at))
        src_date = source_date_for(generated_at)

        prefix = f"{src_date.strftime('%d%m%y')}{session_abbr}"
        seq = seq_by_prefix.get(prefix, 0) + 1
        seq_by_prefix[prefix] = seq
        code = build_signal_code(src_date, session_abbr, seq)

        payload["id"] = code
        row.payload = payload
        row.signal_code = code
        updated += 1

        # Relink attempts that referenced the old integer id (signal_id is TEXT;
        # match the old id cast to text).
        if old_id is not None:
            result = session.execute(
                text(
                    "UPDATE booksmart_data.signal_attempts SET signal_id = :code "
                    "WHERE signal_id = :old_id"
                ),
                {"code": code, "old_id": str(old_id)},
            )
            attempts_relinked += result.rowcount or 0

    return {
        "updated": updated,
        "skipped": skipped,
        "attempts_relinked": attempts_relinked,
    }


def _session_for(dt: datetime) -> str:
    """Wall-clock session label (mirrors KillzoneScheduler.get_current_session)."""
    from datetime import time

    t = dt.astimezone(timezone.utc).time()
    if time(1, 0) <= t <= time(5, 0):
        return "ASIA"
    if time(6, 0) <= t <= time(12, 0):
        return "LONDON"
    if time(12, 0) <= t <= time(21, 0):
        return "NEW_YORK"
    return "OFF_HOURS"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database-url",
        default=None,
        help="booksmart_data read-write URL. Defaults to $DATABASE_URL.",
    )
    args = parser.parse_args()

    url = args.database_url or os.getenv("DATABASE_URL", "")
    url = url.replace("+asyncpg", "+psycopg2")
    if not url:
        print("No database URL — set $DATABASE_URL or pass --database-url", file=sys.stderr)
        sys.exit(2)

    session = sessionmaker(bind=create_engine(url))()
    try:
        summary = backfill_signal_codes(session)
        session.commit()
        print(
            "backfill_signal_codes: updated={updated} skipped={skipped} "
            "attempts_relinked={attempts_relinked}".format(**summary)
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
