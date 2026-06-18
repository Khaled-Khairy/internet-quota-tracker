"""
ISP Profile CRUD service.
"""

from database.connection import DatabaseManager
from models.isp_profile import ISPProfile


class ProfileService:
    """Manages ISP profile operations."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get_all(self) -> list[ISPProfile]:
        """Return all ISP profiles."""
        rows = self._db.fetch_all(
            "SELECT * FROM isp_profiles ORDER BY name"
        )
        return [ISPProfile.from_row(r) for r in rows]

    def get_active(self) -> list[ISPProfile]:
        """Return only active profiles."""
        rows = self._db.fetch_all(
            "SELECT * FROM isp_profiles WHERE is_active = 1 ORDER BY name"
        )
        return [ISPProfile.from_row(r) for r in rows]

    def get_by_id(self, profile_id: int) -> ISPProfile | None:
        """Return a single profile by ID."""
        row = self._db.fetch_one(
            "SELECT * FROM isp_profiles WHERE id = ?", (profile_id,)
        )
        return ISPProfile.from_row(row) if row else None

    def create(self, name: str) -> ISPProfile:
        """Create a new ISP profile."""
        with self._db.transaction() as db:
            cursor = db.execute(
                "INSERT INTO isp_profiles (name) VALUES (?)", (name.strip(),)
            )
            return self.get_by_id(cursor.lastrowid)

    def update(self, profile_id: int, name: str, is_active: bool = True) -> ISPProfile | None:
        """Update an existing profile."""
        with self._db.transaction() as db:
            db.execute(
                "UPDATE isp_profiles SET name = ?, is_active = ? WHERE id = ?",
                (name.strip(), int(is_active), profile_id),
            )
        return self.get_by_id(profile_id)

    def delete(self, profile_id: int) -> bool:
        """Delete a profile and all its quota types (cascading)."""
        with self._db.transaction() as db:
            cursor = db.execute(
                "DELETE FROM isp_profiles WHERE id = ?", (profile_id,)
            )
        return cursor.rowcount > 0

    def exists(self, name: str) -> bool:
        """Check if a profile with the given name already exists."""
        row = self._db.fetch_one(
            "SELECT 1 FROM isp_profiles WHERE name = ?", (name.strip(),)
        )
        return row is not None
