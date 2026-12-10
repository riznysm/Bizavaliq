"""Run versioned SQL as a database owner using a separate direct connection."""

import os
from pathlib import Path

import psycopg

from backend.database import connect_to_url


MIGRATIONS = Path(__file__).resolve().parent.parent / "database"


def migrate(connection):
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(813330991)")
        cursor.execute("CREATE SCHEMA IF NOT EXISTS bizavaliq_migrations")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bizavaliq_migrations.applied (
                filename TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("SELECT filename FROM bizavaliq_migrations.applied")
        applied = {row[0] for row in cursor.fetchall()}
        installed = []
        for path in sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql")):
            if path.name in applied:
                continue
            cursor.execute(path.read_text(encoding="utf-8"))
            cursor.execute(
                "INSERT INTO bizavaliq_migrations.applied (filename) VALUES (%s)",
                (path.name,),
            )
            installed.append(path.name)
    return installed


def main():
    url = os.getenv("BIZAVALIQ_MIGRATION_URL")
    if not url:
        raise SystemExit("Set BIZAVALIQ_MIGRATION_URL to the database owner's direct connection.")
    try:
        with connect_to_url(url) as connection:
            installed = migrate(connection)
    except (psycopg.Error, ValueError) as error:
        code = getattr(error, "sqlstate", None) or type(error).__name__
        raise SystemExit(
            f"Migration failed ({code}). Check the owner connection, schema and bizavaliq_app role."
        ) from None
    print("Applied: " + ", ".join(installed) if installed else "Database is up to date.")


if __name__ == "__main__":
    main()
