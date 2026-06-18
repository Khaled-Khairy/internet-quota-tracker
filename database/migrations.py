"""
Database schema migration runner.
Reads schema.sql on first run and applies incremental migrations.
"""

import os
import sys
from database.connection import DatabaseManager


SCHEMA_VERSION: int = 1


def _get_base_path() -> str:
    """Get the base path for bundled resources (supports PyInstaller)."""
    if getattr(sys, '_MEIPASS', None):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def _read_schema_sql() -> str:
    """Read the schema.sql file bundled with the package."""
    schema_path = os.path.join(_get_base_path(), "database", "schema.sql")
    # Fallback: try same directory (dev mode)
    if not os.path.exists(schema_path):
        schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        return f.read()


def get_current_version(db: DatabaseManager) -> int:
    """Return the current schema version, or 0 if no schema exists."""
    try:
        row = db.fetch_one("SELECT MAX(version) as v FROM schema_version")
        if row and row["v"] is not None:
            return int(row["v"])
        return 0
    except Exception:
        return 0


def initialize_database(db: DatabaseManager) -> None:
    """
    Create all tables if they don't exist and apply pending migrations.
    Called once at application startup.
    """
    current = get_current_version(db)

    if current < 1:
        _apply_v1(db)

    # Future migrations go here:
    # if current < 2:
    #     _apply_v2(db)


def _apply_v1(db: DatabaseManager) -> None:
    """Apply the initial schema (v1)."""
    schema_sql = _read_schema_sql()
    db.executescript(schema_sql)

    # Record the version
    db.execute(
        "INSERT OR IGNORE INTO schema_version (version) VALUES (?)",
        (1,),
    )
    db.commit()

    # Seed default settings
    _seed_defaults(db)


def _seed_defaults(db: DatabaseManager) -> None:
    """Insert default settings and a default ISP profile."""
    # Default settings
    defaults = [
        ("theme", "dark"),
        ("auto_backup", "1"),
        ("backup_on_startup", "1"),
        ("default_profile_id", "1"),
    ]
    db.executemany(
        "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
        defaults,
    )

    # Default ISP profile: WE
    db.execute(
        "INSERT OR IGNORE INTO isp_profiles (name) VALUES (?)",
        ("WE",),
    )
    db.commit()

    # Get profile ID
    row = db.fetch_one("SELECT id FROM isp_profiles WHERE name = 'WE'")
    if row:
        profile_id = row["id"]
        # Default quota types for WE
        quotas = [
            (profile_id, "Main Quota", 140.0, 1),
            (profile_id, "PS Quota", 40.0, 1),
        ]
        db.executemany(
            """INSERT OR IGNORE INTO quota_types (profile_id, name, total_capacity, reset_day)
               VALUES (?, ?, ?, ?)""",
            quotas,
        )
        db.commit()
