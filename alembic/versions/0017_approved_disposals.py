"""Approved disposals AG-2..AG-9: drop dormant legacy tables + dead column.

Revision ID: 0017
Revises: 0016
Create Date: 2026-07-05

Sprint plan Phase 11 (decision 12 / AG-2..AG-9). Every table dropped here is a
dormant, zero-use legacy object verified at build time (no ORM model reference,
no raw SQL, not in ``batch_writer._TABLES``). The operator ``pg_dump``s each
table first via ``scripts/phase11_predrop_dumps.ps1``; this migration performs
only the schema drops.

* AG-2 (0005 legacy signal journal): ``public.signals``, ``public.signal_updates``,
  ``public.signal_outcomes``, ``public.rd_performance``. Dropping ``public.signals``
  removes the class-name collision landmine with ``booksmart_data.signals`` (the
  live store, untouched).
* AG-3: ``public.liquidity_markers``, ``public.max_liquidity_levels`` (0005).
* AG-4: ``public.absorption_at_levels`` (0005).
* AG-9: ``public.iceberg_evaluation_reports`` (0003) — its dormant repository and
  the ``env.py`` migration-managed entries are removed in the same commit.
* AG-5: ``ALTER TABLE public.hedging_pressure DROP COLUMN snapshot_id`` — the dead
  writer column. ``oi_shift_score`` is KEPT (decision 15 / D-e: P9 revived it and
  Phase 11 wires it end-to-end through ``hedging_pressure_update_to_row_dict``).

Downgrade recreates every dropped table at its pre-0017 (== 0005/0003) schema,
schema-qualified to ``public`` so the recreated FKs bind to ``public.signals``
rather than ``booksmart_data.signals``, and restores the ``snapshot_id`` column.
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0017"
down_revision: Union[str, None] = "0016"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Dropped in dependency order (FK dependents before their parent). CASCADE covers
# the FK constraints regardless; the ordering is documentary.
_DROP_TABLES: tuple[str, ...] = (
    "signal_outcomes",
    "signal_updates",
    "signals",
    "rd_performance",
    "liquidity_markers",
    "max_liquidity_levels",
    "absorption_at_levels",
    "iceberg_evaluation_reports",
)


def upgrade() -> None:
    for table_name in _DROP_TABLES:
        op.execute(f"DROP TABLE IF EXISTS public.{table_name} CASCADE;")

    # AG-5: drop the dead writer column; oi_shift_score stays (decision 15 / D-e).
    op.execute("ALTER TABLE public.hedging_pressure DROP COLUMN IF EXISTS snapshot_id;")


def downgrade() -> None:
    # Restore the dead writer column first.
    op.execute(
        "ALTER TABLE public.hedging_pressure ADD COLUMN IF NOT EXISTS snapshot_id INTEGER;"
    )

    # AG-2: 0005 signal journal (parent before FK dependents).
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.signals (
            id SERIAL PRIMARY KEY,
            instrument TEXT NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            killzone TEXT,
            signal_type TEXT NOT NULL,
            entry_price NUMERIC(12, 4),
            stop_loss NUMERIC(12, 4),
            targets JSONB,
            bias_reasoning TEXT,
            confirmation_data JSONB,
            ai_provider TEXT NOT NULL,
            ai_model TEXT NOT NULL,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            status TEXT,
            invalidation_reason TEXT,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.signal_updates (
            id SERIAL PRIMARY KEY,
            signal_id INTEGER REFERENCES public.signals(id),
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            update_type TEXT NOT NULL,
            details TEXT,
            data JSONB,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.signal_outcomes (
            id SERIAL PRIMARY KEY,
            signal_id INTEGER UNIQUE REFERENCES public.signals(id),
            outcome TEXT NOT NULL,
            pnl_ticks NUMERIC(8, 2),
            exit_price NUMERIC(12, 4),
            exit_reason TEXT,
            duration_seconds INTEGER,
            context_snapshot JSONB,
            indicator_accuracy JSONB,
            hedging_pressure_aligned BOOLEAN,
            ai_review TEXT,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.rd_performance (
            date DATE NOT NULL,
            instrument TEXT NOT NULL,
            total_signals INTEGER,
            wins INTEGER,
            losses INTEGER,
            breakevens INTEGER,
            total_pnl_ticks NUMERIC(10, 2),
            avg_win_ticks NUMERIC(8, 2),
            avg_loss_ticks NUMERIC(8, 2),
            profit_factor NUMERIC(6, 3),
            best_killzone TEXT,
            worst_killzone TEXT,
            hedging_aligned_win_rate NUMERIC(5, 2),
            hedging_against_win_rate NUMERIC(5, 2),
            weekly_summary TEXT,
            PRIMARY KEY (date, instrument)
        );
        """
    )

    # AG-3: 0005 legacy liquidity tables.
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.liquidity_markers (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            volume_delta INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            side TEXT NOT NULL,
            bbo_distance_ticks INTEGER,
            liquidity_before INTEGER,
            liquidity_after INTEGER,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_liquidity_markers_timestamp "
        "ON public.liquidity_markers (timestamp);"
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.max_liquidity_levels (
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            side TEXT NOT NULL,
            rank INTEGER NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            volume INTEGER NOT NULL,
            bbo_distance_ticks INTEGER,
            duration_seconds NUMERIC(8, 2),
            PRIMARY KEY (timestamp, instrument, side, rank)
        );
        """
    )

    # AG-4: 0005 absorption-at-levels.
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.absorption_at_levels (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            absorption_volume INTEGER NOT NULL,
            liquidity_volume INTEGER NOT NULL,
            level_role TEXT NOT NULL,
            outcome TEXT NOT NULL,
            side TEXT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_absorption_at_levels_timestamp "
        "ON public.absorption_at_levels (timestamp);"
    )

    # AG-9: 0003 iceberg evaluation reports.
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS public.iceberg_evaluation_reports (
            timestamp_ns BIGINT NOT NULL,
            instrument TEXT NOT NULL,
            iceberg_type TEXT NOT NULL,
            prediction_method TEXT NOT NULL,
            training_window_start_ns BIGINT NOT NULL,
            training_window_end_ns BIGINT NOT NULL,
            test_window_start_ns BIGINT NOT NULL,
            test_window_end_ns BIGINT NOT NULL,
            n_icebergs INTEGER NOT NULL,
            n_tranches_evaluated INTEGER NOT NULL,
            accuracy NUMERIC(10, 4) NOT NULL,
            precision_score NUMERIC(10, 4) NOT NULL,
            recall NUMERIC(10, 4) NOT NULL,
            f1 NUMERIC(10, 4) NOT NULL,
            confusion_matrix JSONB NOT NULL,
            mae NUMERIC(14, 2) NOT NULL,
            rmse NUMERIC(14, 2) NOT NULL,
            mae_pct_of_mean_total NUMERIC(10, 4) NOT NULL,
            rmse_pct_of_mean_total NUMERIC(10, 4) NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT now(),
            PRIMARY KEY (timestamp_ns, instrument, iceberg_type, prediction_method)
        );
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_iceberg_eval_reports_lookup "
        "ON public.iceberg_evaluation_reports "
        "(instrument, iceberg_type, prediction_method, timestamp_ns DESC);"
    )
