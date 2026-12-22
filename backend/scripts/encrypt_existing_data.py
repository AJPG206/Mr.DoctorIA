"""
Encrypt patient data stored before encryption was applied (PostgreSQL)

Make a backup first, set ENCRYPTION_KEY, and run from the project root:
    python -m backend.scripts.encrypt_existing_data

Everything happens in one transaction, and it is safe to run it again.
"""

import json

from sqlalchemy import inspect, text

from backend.app.database import engine as default_engine
from backend.app.models.database_models import Patient, Prediction
from backend.app.utils.encryption import PREFIX, Encrypted, encryption_manager


def migrate(engine) -> int:
    """Returns how many rows were encrypted"""
    migrated = 0
    with engine.begin() as connection:
        for table in (Patient.__table__, Prediction.__table__):
            names = [c.name for c in table.columns if isinstance(c.type, Encrypted)]
            # Nobody may write plain text while the columns change
            connection.execute(text(f"LOCK TABLE {table.name} IN ACCESS EXCLUSIVE MODE"))
            # Read before changing types, so numbers and JSON keep their type
            rows = connection.execute(
                text(f"SELECT id, {', '.join(names)} FROM {table.name}")
            ).mappings().all()

            types = {
                c["name"]: str(c["type"]) for c in inspect(connection).get_columns(table.name)
            }
            for name in names:
                if types[name] != "TEXT":
                    connection.execute(text(
                        f"ALTER TABLE {table.name} ALTER COLUMN {name} "
                        f"TYPE text USING NULLIF({name}::text, 'null')"  # JSON null
                    ))

            for row in rows:
                pending = {
                    name: None if row[name] is None
                    else encryption_manager.encrypt(json.dumps(row[name]))
                    for name in names
                    if not str(row[name]).startswith(PREFIX)
                }
                if not any(pending.values()):
                    continue
                assignments = ", ".join(f"{name} = :{name}" for name in pending)
                connection.execute(
                    text(f"UPDATE {table.name} SET {assignments} WHERE id = :id"),
                    {**pending, "id": row["id"]},
                )
                migrated += 1
    return migrated


if __name__ == "__main__":
    print(f"Filas cifradas: {migrate(default_engine)}")
