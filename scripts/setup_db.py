"""Setup script for initializing the database.

The SQLite app-state store (``options.db``) is retired. The one true path is
Postgres/TimescaleDB schema migrations via Alembic against ``DATABASE_URL``.
"""

import sys


def main() -> int:
    if any(arg == "--sqlite" or arg.startswith("--sqlite") for arg in sys.argv[1:]):
        print(
            "[ERROR] SQLite is retired. options.db no longer exists on any path.\n"
            "        Remove the --sqlite flag; the database is Postgres/TimescaleDB."
        )
        return 1

    print("Database setup: run 'alembic upgrade head' against DATABASE_URL.")
    print("  - PostgreSQL/TimescaleDB: docker compose up, then 'alembic upgrade head'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
