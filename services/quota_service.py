"""
Quota Type CRUD service.
"""

from database.connection import DatabaseManager
from models.quota_type import QuotaType


class QuotaService:
    """Manages quota type operations."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get_by_profile(self, profile_id: int) -> list[QuotaType]:
        """Return all quota types for a given profile."""
        rows = self._db.fetch_all(
            "SELECT * FROM quota_types WHERE profile_id = ? ORDER BY name",
            (profile_id,),
        )
        return [QuotaType.from_row(r) for r in rows]

    def get_by_id(self, quota_id: int) -> QuotaType | None:
        """Return a single quota type by ID."""
        row = self._db.fetch_one(
            "SELECT * FROM quota_types WHERE id = ?", (quota_id,)
        )
        return QuotaType.from_row(row) if row else None

    def get_all(self) -> list[QuotaType]:
        """Return all quota types across all profiles."""
        rows = self._db.fetch_all("SELECT * FROM quota_types ORDER BY profile_id, name")
        return [QuotaType.from_row(r) for r in rows]

    def create(
        self,
        profile_id: int,
        name: str,
        total_capacity: float,
        reset_day: int = 1,
        warn_25: bool = True,
        warn_50: bool = True,
        warn_75: bool = True,
        warn_90: bool = True,
        warn_95: bool = True,
    ) -> QuotaType:
        """Create a new quota type."""
        with self._db.transaction() as db:
            cursor = db.execute(
                """INSERT INTO quota_types
                   (profile_id, name, total_capacity, reset_day,
                    warn_25, warn_50, warn_75, warn_90, warn_95)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    profile_id, name.strip(), total_capacity, reset_day,
                    int(warn_25), int(warn_50), int(warn_75),
                    int(warn_90), int(warn_95),
                ),
            )
        return self.get_by_id(cursor.lastrowid)

    def update(
        self,
        quota_id: int,
        name: str | None = None,
        total_capacity: float | None = None,
        reset_day: int | None = None,
        warn_25: bool | None = None,
        warn_50: bool | None = None,
        warn_75: bool | None = None,
        warn_90: bool | None = None,
        warn_95: bool | None = None,
    ) -> QuotaType | None:
        """Update an existing quota type. Only non-None fields are updated."""
        current = self.get_by_id(quota_id)
        if not current:
            return None

        with self._db.transaction() as db:
            db.execute(
                """UPDATE quota_types SET
                       name = ?, total_capacity = ?, reset_day = ?,
                       warn_25 = ?, warn_50 = ?, warn_75 = ?,
                       warn_90 = ?, warn_95 = ?
                   WHERE id = ?""",
                (
                    name.strip() if name is not None else current.name,
                    total_capacity if total_capacity is not None else current.total_capacity,
                    reset_day if reset_day is not None else current.reset_day,
                    int(warn_25 if warn_25 is not None else current.warn_25),
                    int(warn_50 if warn_50 is not None else current.warn_50),
                    int(warn_75 if warn_75 is not None else current.warn_75),
                    int(warn_90 if warn_90 is not None else current.warn_90),
                    int(warn_95 if warn_95 is not None else current.warn_95),
                    quota_id,
                ),
            )
        return self.get_by_id(quota_id)

    def delete(self, quota_id: int) -> bool:
        """Delete a quota type and all its records (cascading)."""
        with self._db.transaction() as db:
            cursor = db.execute(
                "DELETE FROM quota_types WHERE id = ?", (quota_id,)
            )
        return cursor.rowcount > 0
