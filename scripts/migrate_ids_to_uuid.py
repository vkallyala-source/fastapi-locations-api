#!/usr/bin/env python3
"""Migrate numeric/integer `id` values in the `addresses` table to UUID4 strings.

Usage:
    .venv\Scripts\Activate.ps1
    python scripts\migrate_ids_to_uuid.py

This script will:
- If using SQLite, make a timestamped backup of the DB file.
- For each row in `addresses` whose `id` looks like an integer, replace it
  with a generated UUID4 string.

Note: If your app has other tables referencing `addresses.id` as a foreign
key, you'll need to update those references as well. This repo's schema has no
such foreign keys by default.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path
from uuid import uuid4
import time

from sqlalchemy import text

from app.core.config import settings
from app.database import engine


def backup_sqlite(db_url: str) -> None:
    if not db_url.startswith("sqlite:///"):
        return
    # extract path after sqlite:/// (absolute path)
    path = db_url.replace("sqlite:///", "")
    db_path = Path(path)
    if not db_path.exists():
        print(f"DB file {db_path} not found; skipping backup")
        return
    stamp = time.strftime("%Y%m%d%H%M%S")
    backup = db_path.with_name(f"{db_path.name}.{stamp}.bak")
    shutil.copy2(db_path, backup)
    print(f"Backed up {db_path} -> {backup}")


def looks_like_int(val) -> bool:
    if val is None:
        return False
    if isinstance(val, int):
        return True
    if isinstance(val, str):
        return val.isdigit()
    return False


def migrate():
    db_url = settings.database_url
    print(f"Using database: {db_url}")

    backup_sqlite(db_url)

    with engine.begin() as conn:
        rows = conn.execute(text("SELECT * FROM addresses")).mappings().all()
        if not rows:
            print("No rows found in addresses table; nothing to do.")
            return

        # Create new table with id as TEXT primary key
        conn.execute(text(
            "CREATE TABLE IF NOT EXISTS addresses_new ("
            "id TEXT PRIMARY KEY, street TEXT NOT NULL, city TEXT NOT NULL, state TEXT NOT NULL, "
            "country TEXT NOT NULL, latitude REAL NOT NULL, longitude REAL NOT NULL, "
            "created_at TEXT, updated_at TEXT, `default` INTEGER NOT NULL DEFAULT 0)"
        ))

        mapping = []
        for row in rows:
            old_id = row.get("id")
            # Preserve existing string ids; generate uuid for numeric ids
            if looks_like_int(old_id):
                new_id = str(uuid4())
            else:
                new_id = str(old_id)

            params = {
                "id": new_id,
                "street": row.get("street"),
                "city": row.get("city"),
                "state": row.get("state"),
                "country": row.get("country"),
                "latitude": row.get("latitude"),
                "longitude": row.get("longitude"),
                "created_at": row.get("created_at"),
                "updated_at": row.get("updated_at"),
                "default": int(row.get("default")) if row.get("default") is not None else 0,
            }

            conn.execute(
                text("INSERT INTO addresses_new (id, street, city, state, country, latitude, longitude, created_at, updated_at, `default`) VALUES (:id, :street, :city, :state, :country, :latitude, :longitude, :created_at, :updated_at, :default)"),
                params,
            )

            if str(new_id) != str(old_id):
                mapping.append((old_id, new_id))

        # Replace old table
        conn.execute(text("DROP TABLE addresses"))
        conn.execute(text("ALTER TABLE addresses_new RENAME TO addresses"))

        if mapping:
            print(f"Replaced {len(mapping)} IDs. Sample updates:")
            for old, new in mapping[:10]:
                print(f"  {old} -> {new}")
        else:
            print("No numeric IDs found; table recreated but no ids changed.")


if __name__ == "__main__":
    try:
        migrate()
        print("Migration finished.")
    except Exception as exc:
        print("Migration failed:", exc, file=sys.stderr)
        sys.exit(1)
