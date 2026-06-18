"""
App Settings model.
"""

from dataclasses import dataclass


@dataclass
class AppSettings:
    """Application-level settings loaded from the key-value store."""

    theme: str = "dark"
    auto_backup: bool = True
    backup_on_startup: bool = True
    default_profile_id: int = 1

    @classmethod
    def from_dict(cls, d: dict[str, str]) -> "AppSettings":
        """Create AppSettings from a dict of key-value pairs."""
        return cls(
            theme=d.get("theme", "dark"),
            auto_backup=d.get("auto_backup", "1") == "1",
            backup_on_startup=d.get("backup_on_startup", "1") == "1",
            default_profile_id=int(d.get("default_profile_id", "1")),
        )

    def to_dict(self) -> dict[str, str]:
        """Serialize to a dict for storage."""
        return {
            "theme": self.theme,
            "auto_backup": "1" if self.auto_backup else "0",
            "backup_on_startup": "1" if self.backup_on_startup else "0",
            "default_profile_id": str(self.default_profile_id),
        }
