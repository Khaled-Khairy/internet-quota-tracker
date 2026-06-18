"""
Daily Record model.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class DailyRecord:
    """Represents a single daily quota reading."""

    id: Optional[int] = None
    quota_type_id: int = 0
    record_date: str = ""  # YYYY-MM-DD
    remaining: float = 0.0  # GB remaining
    daily_usage: Optional[float] = None  # GB used that day (calculated)
    notes: Optional[str] = None
    created_at: str = ""
    updated_at: str = ""

    @classmethod
    def from_row(cls, row) -> "DailyRecord":
        """Create a DailyRecord from a sqlite3.Row."""
        return cls(
            id=row["id"],
            quota_type_id=row["quota_type_id"],
            record_date=row["record_date"],
            remaining=row["remaining"],
            daily_usage=row["daily_usage"],
            notes=row["notes"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    @property
    def used(self) -> Optional[float]:
        """Return the daily usage, or None if not calculated yet."""
        return self.daily_usage
