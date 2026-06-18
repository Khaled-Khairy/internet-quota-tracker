"""
Goal model.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Goal:
    """A user-defined consumption goal (e.g. 'Use less than 4 GB/day')."""

    id: Optional[int] = None
    quota_type_id: int = 0
    description: str = ""
    target_value: float = 0.0  # GB
    period: str = "daily"  # daily | weekly | monthly
    is_active: bool = True
    created_at: str = ""

    def __post_init__(self) -> None:
        if isinstance(self.is_active, int):
            self.is_active = bool(self.is_active)

    @classmethod
    def from_row(cls, row) -> "Goal":
        """Create a Goal from a sqlite3.Row."""
        return cls(
            id=row["id"],
            quota_type_id=row["quota_type_id"],
            description=row["description"],
            target_value=row["target_value"],
            period=row["period"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
        )
