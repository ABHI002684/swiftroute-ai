
import os
from datetime import datetime, timezone

from sqlalchemy import (
    Integer,
    create_engine,
    func,
    inspect,
    insert,
    select,
    text,
)

# Import every model so all five tables are registered in Base.metadata.
from app.models.employee import Employee
from app.models.delivery import Delivery
from app.models.delivery_event import DeliveryEvent
from app.models.conversation import Conversation, ConversationMessage
from app.core.database import Base


SOURCE_URL = "sqlite:///./swiftroute.db"
BATCH_SIZE = 500


def normalize_postgres_url(url: str) -> str:
    if url.startswith("postgresql://"):
        return url.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )
    if url.startswith("postgres://"):
        return url.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    return url


def normalize_row(table, row):
    result = dict(row)

    # SQLite does not preserve timezone information when reading
    # DateTime(timezone=True) columns. Our application stores UTC.
    for column in table.columns:
        value = result.get(column.name)

        if (
            isinstance(value, datetime)
            and getattr(column.type, "timezone", False)
            and value.tzinfo is None
        ):
            result[column.name] = value.replace(tzinfo=timezone.utc)

    return result


def main():
    neon_url = os.environ.get("NEON_DATABASE_URL")

    if not neon_url:
        raise RuntimeError("NEON_DATABASE_URL environment variable is missing")

    neon_url = normalize_postgres_url(neon_url)

    source_engine = create_engine(SOURCE_URL)
    target_engine = create_engine(
        neon_url,
        pool_pre_ping=True,
    )

    try:
        tables = Base.metadata.sorted_tables
        expected_tables = {table.name for table in tables}

        # Refuse to write if the Neon public schema is not empty.
        existing_tables = set(
            inspect(target_engine).get_table_names(schema="public")
        )

        if existing_tables:
            raise RuntimeError(
                "Neon is not empty. Found tables: "
                + ", ".join(sorted(existing_tables))
                + ". Migration aborted without modifying them."
            )

        source_tables = set(inspect(source_engine).get_table_names())

        missing_tables = expected_tables - source_tables
        if missing_tables:
            raise RuntimeError(
                "SQLite is missing expected tables: "
                + ", ".join(sorted(missing_tables))
            )

        source_counts = {}

        with source_engine.connect() as source:
            for table in tables:
                source_counts[table.name] = source.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

        print("Source SQLite record counts:")
        for name, count in source_counts.items():
            print(f"  {name}: {count}")

        # Create destination tables from the existing models.
        Base.metadata.create_all(target_engine)

        # Copy all rows in dependency order in one transaction.
        with source_engine.connect() as source:
            with target_engine.begin() as target:
                for table in tables:
                    rows = source.execute(select(table)).mappings().all()

                    if not rows:
                        print(f"Skipping empty table: {table.name}")
                        continue

                    print(f"Migrating {table.name}: {len(rows)} rows")

                    for start in range(0, len(rows), BATCH_SIZE):
                        batch = [
                            normalize_row(table, row)
                            for row in rows[start : start + BATCH_SIZE]
                        ]
                        target.execute(insert(table), batch)

                # Reset PostgreSQL sequences for integer primary keys.
                for table in tables:
                    primary_keys = list(table.primary_key.columns)

                    if len(primary_keys) != 1:
                        continue

                    pk = primary_keys[0]

                    if not isinstance(pk.type, Integer):
                        continue

                    sequence = target.execute(
                        text(
                            "SELECT pg_get_serial_sequence(:table_name, :column_name)"
                        ),
                        {
                            "table_name": f"public.{table.name}",
                            "column_name": pk.name,
                        },
                    ).scalar_one_or_none()

                    if not sequence:
                        continue

                    max_id = target.execute(
                        select(func.max(pk))
                    ).scalar_one()

                    if max_id is None:
                        target.execute(
                            text(
                                "SELECT setval(CAST(:sequence AS regclass), 1, false)"
                            ),
                            {"sequence": sequence},
                        )
                    else:
                        target.execute(
                            text(
                                "SELECT setval(CAST(:sequence AS regclass), :value, true)"
                            ),
                            {
                                "sequence": sequence,
                                "value": max_id,
                            },
                        )

        # Verify the migrated record counts.
        print("\nMigration verification:")

        with target_engine.connect() as target:
            failed = False

            for table in tables:
                destination_count = target.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                source_count = source_counts[table.name]
                status = "OK" if source_count == destination_count else "MISMATCH"

                print(
                    f"  {table.name}: "
                    f"SQLite={source_count}, Neon={destination_count} [{status}]"
                )

                if source_count != destination_count:
                    failed = True

            if failed:
                raise RuntimeError("Record count verification failed")

        print("\nMigration completed successfully.")

    finally:
        source_engine.dispose()
        target_engine.dispose()


if __name__ == "__main__":
    main()
