"""
Backup service — manual and automatic SQLite database backups.
"""

import os
import shutil
from datetime import datetime

from database.connection import DatabaseManager
from utils.constants import BACKUP_DIR, BACKUP_EXT


class BackupService:
    """Handles database backup and restore operations."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db
        # Backup dir is relative to the DB file
        db_dir = os.path.dirname(db.db_path)
        self._backup_dir = os.path.join(os.path.dirname(db_dir), BACKUP_DIR)
        os.makedirs(self._backup_dir, exist_ok=True)

    @property
    def backup_dir(self) -> str:
        return self._backup_dir

    def create_backup(self, label: str | None = None) -> str:
        """
        Create a backup of the current database.
        Returns the path to the backup file.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        if label:
            filename = f"{timestamp}_{label}{BACKUP_EXT}"
        else:
            filename = f"{timestamp}{BACKUP_EXT}"

        backup_path = os.path.join(self._backup_dir, filename)

        # Use SQLite's backup API for a consistent snapshot
        import sqlite3
        dest = sqlite3.connect(backup_path)
        try:
            self._db.connection.backup(dest)
        finally:
            dest.close()

        # Log the backup
        with self._db.transaction() as db:
            db.execute(
                "INSERT INTO backup_log (file_path) VALUES (?)",
                (backup_path,),
            )

        return backup_path

    def restore_backup(self, backup_path: str) -> bool:
        """
        Restore the database from a backup file.
        Returns True if successful.
        """
        if not os.path.exists(backup_path):
            return False

        # Close current connection, copy backup over, reconnect
        db_path = self._db.db_path
        self._db.close()

        try:
            shutil.copy2(backup_path, db_path)
        except Exception:
            return False

        # Reset the singleton to force reconnection
        DatabaseManager.reset()
        return True

    def list_backups(self) -> list[dict[str, str]]:
        """
        List all available backup files, newest first.
        Returns list of dicts with 'path', 'filename', 'size', 'date'.
        """
        backups: list[dict[str, str]] = []
        if not os.path.exists(self._backup_dir):
            return backups

        for f in sorted(os.listdir(self._backup_dir), reverse=True):
            if f.endswith(BACKUP_EXT):
                full_path = os.path.join(self._backup_dir, f)
                size_mb = os.path.getsize(full_path) / (1024 * 1024)
                backups.append({
                    "path": full_path,
                    "filename": f,
                    "size": f"{size_mb:.2f} MB",
                    "date": f.replace(BACKUP_EXT, "").replace("_", " "),
                })

        return backups

    def delete_backup(self, backup_path: str) -> bool:
        """Delete a backup file."""
        try:
            if os.path.exists(backup_path):
                os.remove(backup_path)
                return True
        except Exception:
            pass
        return False

    def auto_backup_if_needed(self) -> str | None:
        """
        Create a daily auto-backup if one hasn't been made today.
        Returns the backup path, or None if already backed up today.
        """
        today = datetime.now().strftime("%Y-%m-%d")
        for f in os.listdir(self._backup_dir):
            if f.startswith(today) and f.endswith(BACKUP_EXT):
                return None  # Already backed up today

        return self.create_backup(label="auto")
