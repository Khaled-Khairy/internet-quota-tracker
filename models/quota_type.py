"""
Quota Type model.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class QuotaType:
    """Represents a quota category (e.g. Main Quota, PS Quota)."""

    id: Optional[int] = None
    profile_id: int = 0
    name: str = ""
    total_capacity: float = 0.0  # GB
    reset_day: int = 1  # Day of month (1-28)
    warn_25: bool = True
    warn_50: bool = True
    warn_75: bool = True
    warn_90: bool = True
    warn_95: bool = True
    created_at: str = ""

    def __post_init__(self) -> None:
        for attr in ("warn_25", "warn_50", "warn_75", "warn_90", "warn_95"):
            val = getattr(self, attr)
            if isinstance(val, int):
                setattr(self, attr, bool(val))

    @classmethod
    def from_row(cls, row) -> "QuotaType":
        """Create a QuotaType from a sqlite3.Row."""
        return cls(
            id=row["id"],
            profile_id=row["profile_id"],
            name=row["name"],
            total_capacity=row["total_capacity"],
            reset_day=row["reset_day"],
            warn_25=bool(row["warn_25"]),
            warn_50=bool(row["warn_50"]),
            warn_75=bool(row["warn_75"]),
            warn_90=bool(row["warn_90"]),
            warn_95=bool(row["warn_95"]),
            created_at=row["created_at"],
        )

    @property
    def thresholds(self) -> list[int]:
        """Return enabled warning thresholds as percentages."""
        result: list[int] = []
        if self.warn_25:
            result.append(25)
        if self.warn_50:
            result.append(50)
        if self.warn_75:
            result.append(75)
        if self.warn_90:
            result.append(90)
        if self.warn_95:
            result.append(95)
        return result
