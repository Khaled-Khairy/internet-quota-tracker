"""
App Settings service — theme, preferences, key-value persistence.
"""

from database.connection import DatabaseManager
from models.settings import AppSettings


class SettingsService:
    """Manages application settings."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get_all(self) -> AppSettings:
        """Load all settings into an AppSettings object."""
        rows = self._db.fetch_all("SELECT key, value FROM settings")
        d = {row["key"]: row["value"] for row in rows}
        return AppSettings.from_dict(d)

    def get(self, key: str, default: str = "") -> str:
        """Get a single setting value."""
        row = self._db.fetch_one(
            "SELECT value FROM settings WHERE key = ?", (key,)
        )
        return row["value"] if row else default

    def set(self, key: str, value: str) -> None:
        """Set a single setting value (insert or update)."""
        with self._db.transaction() as db:
            db.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )

    def save(self, settings: AppSettings) -> None:
        """Persist an entire AppSettings object."""
        d = settings.to_dict()
        with self._db.transaction() as db:
            for key, value in d.items():
                db.execute(
                    "INSERT INTO settings (key, value) VALUES (?, ?) "
                    "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (key, value),
                )

    def get_theme(self) -> str:
        """Get the current theme ('dark' or 'light')."""
        return self.get("theme", "dark")

    def set_theme(self, theme: str) -> None:
        """Set the theme preference."""
        self.set("theme", theme)

    def get_default_profile_id(self) -> int:
        """Get the default profile ID."""
        return int(self.get("default_profile_id", "1"))

    def set_default_profile_id(self, profile_id: int) -> None:
        """Set the default profile ID."""
        self.set("default_profile_id", str(profile_id))
