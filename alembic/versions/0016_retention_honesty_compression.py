"""Bounded retention everywhere + session_cvd honesty + widened compression.

Revision ID: 0016
Revises: 0015
Create Date: 2026-07-04

Sprint plan Phase 6.1 (findings ``delta-metrics-firehose-no-retention``,
``bbo-retention-oversized``, ``mbp-snapshots-unconsumed``,
``backfill-vs-compression-overlap``, ``schema-tells-lies`` — session_cvd half):

* Firehose retention: add 30d retention policies to ``delta_metrics``,
  ``session_cvd`` and ``svi_metrics`` (they had compression but no retention).
  The values are the P0-confirmed settings defaults, hard-coded here; the weekly
  reconcile job (main.py) owns future drift.
* Compression window (DC-11): widen ``trades`` + ``minute_bars`` compress_after
  from 3d (0013) to 14d, so deep backfill lands before compression catches up
  (lookback 3d + margin).
* ``mbp_snapshots`` retention: 90d (0013) -> 14d.
* ``session_cvd`` honesty (17A): the value column does NOT hold a whole-session
  cumulative delta — it resets more often than the daily session boundary
  (contract roll, daily session reset, and each new intraday session window). Per
  Phase 6.1, because the reset boundary is not the daily session, the value column
  is renamed ``session_cvd`` -> ``window_cvd`` to match the verified semantics. The
  buy/sell volume columns are no longer populated (writer writes NULL), so their
  NOT NULL is dropped.

Idempotent policy replacements (remove-if-exists + add). Downgrade restores the
prior windows, renames ``window_cvd`` back to ``session_cvd``, and re-imposes NOT
NULL on the buy/sell columns.
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0016"
down_revision: Union[str, None] = "0015"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _replace_retention(table: str, days: int) -> None:
    op.execute(f"SELECT remove_retention_policy('{table}', if_exists => true);")
    op.execute(
        f"SELECT add_retention_policy('{table}', drop_after => INTERVAL '{days} days');"
    )


def _replace_compression(table: str, days: int) -> None:
    op.execute(f"SELECT remove_compression_policy('{table}', if_exists => true);")
    op.execute(f"SELECT add_compression_policy('{table}', INTERVAL '{days} days');")


def upgrade() -> None:
    # ── Firehose retention (decision 5): 30d bounded on the metric hypertables ─
    _replace_retention("delta_metrics", 30)
    _replace_retention("session_cvd", 30)
    _replace_retention("svi_metrics", 30)

    # ── mbp_snapshots retention 90d -> 14d (decision 6) ──────────────────────
    _replace_retention("mbp_snapshots", 14)

    # ── Compression window 3d -> 14d for the backfill targets (DC-11) ────────
    _replace_compression("trades", 14)
    _replace_compression("minute_bars", 14)

    # ── session_cvd honesty (17A): NULLable buy/sell + honest value column name ─
    op.execute("ALTER TABLE session_cvd ALTER COLUMN session_buy_volume DROP NOT NULL;")
    op.execute("ALTER TABLE session_cvd ALTER COLUMN session_sell_volume DROP NOT NULL;")
    # The value column resets more often than the daily session boundary (contract
    # roll, daily session reset, and each new intraday session window), so per
    # Phase 6.1 it is renamed to a truthful, non-session-scoped name rather than
    # kept under the misleading ``session_cvd`` label.
    op.execute("ALTER TABLE session_cvd RENAME COLUMN session_cvd TO window_cvd;")
    op.execute(
        "COMMENT ON COLUMN session_cvd.window_cvd IS "
        "'CVD (buy minus sell) for the active intraday window. Reset at contract "
        "roll, the daily session boundary, and when a new intraday session window "
        "begins — NOT a whole-session cumulative delta.';"
    )


def downgrade() -> None:
    op.execute("COMMENT ON COLUMN session_cvd.window_cvd IS NULL;")
    op.execute("ALTER TABLE session_cvd RENAME COLUMN window_cvd TO session_cvd;")
    op.execute(
        "UPDATE session_cvd SET session_buy_volume = 0 WHERE session_buy_volume IS NULL;"
    )
    op.execute(
        "UPDATE session_cvd SET session_sell_volume = 0 WHERE session_sell_volume IS NULL;"
    )
    op.execute("ALTER TABLE session_cvd ALTER COLUMN session_buy_volume SET NOT NULL;")
    op.execute("ALTER TABLE session_cvd ALTER COLUMN session_sell_volume SET NOT NULL;")

    # Restore 3d compression windows (0013 baseline).
    _replace_compression("trades", 3)
    _replace_compression("minute_bars", 3)

    # Restore mbp retention to the 0013 baseline (90d).
    _replace_retention("mbp_snapshots", 90)

    # delta_metrics / session_cvd / svi_metrics had no retention before 0016.
    op.execute("SELECT remove_retention_policy('delta_metrics', if_exists => true);")
    op.execute("SELECT remove_retention_policy('session_cvd', if_exists => true);")
    op.execute("SELECT remove_retention_policy('svi_metrics', if_exists => true);")
