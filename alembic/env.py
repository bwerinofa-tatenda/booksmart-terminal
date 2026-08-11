"""Alembic env.py for async PostgreSQL migrations."""

import asyncio
import os
import sys
from pathlib import Path

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from booksmart.core import (
    booksmart_data_models,  # noqa: F401 — force model registration
    models,  # noqa: F401 — force model registration
)
from booksmart.core.database import Base

# Same reason as the two above. Without it autogenerate sees three tables in the
# database that are absent from the metadata and writes DROP TABLE for them.
from booksmart.journal import models as journal_models  # noqa: F401,E402

target_metadata = Base.metadata

config = context.config

MIGRATION_MANAGED_TABLES: set[str] = set()
MIGRATION_MANAGED_INDEXES = {
    "delta_metrics_timestamp_idx",
    "session_cvd_timestamp_idx",
    "svi_metrics_timestamp_idx",
    "system_metrics_time_idx",
}


def include_object(object_, name, type_, reflected, compare_to):
    if reflected and compare_to is None:
        if type_ == "table" and name in MIGRATION_MANAGED_TABLES:
            return False
        if type_ == "index" and name in MIGRATION_MANAGED_INDEXES:
            return False
    return True

# Override with env var if set
db_url = os.getenv("DATABASE_URL", "")
if db_url:
    config.set_main_option("sqlalchemy.url", db_url)


def run_migrations_offline():
    """Run migrations in 'offline' mode (generates SQL)."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        include_object=include_object,
        include_schemas=True,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        include_object=include_object,
        include_schemas=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations():
    """Run migrations in 'online' mode with async engine."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online():
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
