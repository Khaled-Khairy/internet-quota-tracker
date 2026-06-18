"""
ISP Profile model.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ISPProfile:
    """Represents an Internet Service Provider profile."""

    id: Optional[int] = None
    name: str = ""
    is_active: bool = True
    created_at: str = ""

    # Transient (not stored directly) — loaded via joins
    quota_types: list = field(default_factory=list)

    def __post_init__(self) -> None:
        if isinstance(self.is_active, int):
            self.is_active = bool(self.is_active)

    @classmethod
    def from_row(cls, row) -> "ISPProfile":
        """Create an ISPProfile from a sqlite3.Row."""
        return cls(
            id=row["id"],
            name=row["name"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
        )
