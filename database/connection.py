"""
SQLite database connection manager (singleton pattern).
Handles connection lifecycle, foreign key enforcement, and WAL mode.
"""

import sqlite3
import os
import threading
from typing import Optional, Any


class DatabaseManager:
    """Thread-safe singleton database connection manager."""

    _instance: Optional["DatabaseManager"] = None
    _lock: threading.Lock = threading.Lock()

    def __new__(cls, db_path: Optional[str] = None) -> "DatabaseManager":
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self, db_path: Optional[str] = None) -> None:
        if self._initialized:
            return
        self._initialized = True

        if db_path is None:
            # When running as PyInstaller EXE, store DB next to the EXE
            import sys
            if getattr(sys, '_MEIPASS', None):
                base_dir = os.path.dirname(sys.executable)
            else:
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "data", "quota_tracker.db")

        self._db_path: str = db_path
        os.makedirs(os.path.dirname(self._db_path), exist_ok=True)

        self._local = threading.local()
        self._connect()
        self._configure()

    # ------------------------------------------------------------------
    # Connection helpers
    # ------------------------------------------------------------------

    def _connect(self) -> None:
        """Create a thread-local connection."""
        self._local.conn = sqlite3.connect(
            self._db_path,
            detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
        )
        self._local.conn.row_factory = sqlite3.Row

    def _configure(self) -> None:
        """Enable WAL mode and foreign keys."""
        conn = self.connection
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")

    @property
    def connection(self) -> sqlite3.Connection:
        """Return the thread-local connection, creating one if needed."""
        conn: Optional[sqlite3.Connection] = getattr(self._local, "conn", None)
        if conn is None:
            self._connect()
            self._configure()
        return self._local.conn

    @property
    def db_path(self) -> str:
        return self._db_path

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> sqlite3.Cursor:
        """Execute a single SQL statement and return the cursor."""
        return self.connection.execute(sql, params)

    def executemany(self, sql: str, seq: list[tuple[Any, ...]]) -> sqlite3.Cursor:
        """Execute a SQL statement against all parameter sequences."""
        return self.connection.executemany(sql, seq)

    def executescript(self, sql_script: str) -> sqlite3.Cursor:
        """Execute a multi-statement SQL script."""
        return self.connection.executescript(sql_script)

    def fetch_one(self, sql: str, params: tuple[Any, ...] = ()) -> Optional[sqlite3.Row]:
        """Execute and return a single row."""
        cursor = self.execute(sql, params)
        return cursor.fetchone()

    def fetch_all(self, sql: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        """Execute and return all rows."""
        cursor = self.execute(sql, params)
        return cursor.fetchall()

    def commit(self) -> None:
        """Commit the current transaction."""
        self.connection.commit()

    def rollback(self) -> None:
        """Roll back the current transaction."""
        self.connection.rollback()

    def close(self) -> None:
        """Close the thread-local connection."""
        conn: Optional[sqlite3.Connection] = getattr(self._local, "conn", None)
        if conn is not None:
            conn.close()
            self._local.conn = None

    # ------------------------------------------------------------------
    # Context manager
    # ------------------------------------------------------------------

    def transaction(self):
        """Return a context manager that auto-commits or rolls back."""
        return _TransactionContext(self)

    @classmethod
    def reset(cls) -> None:
        """Reset the singleton (useful for testing)."""
        with cls._lock:
            if cls._instance is not None:
                cls._instance.close()
                cls._instance = None


class _TransactionContext:
    """Context manager for atomic transactions."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def __enter__(self) -> DatabaseManager:
        return self._db

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> bool:
        if exc_type is not None:
            self._db.rollback()
        else:
            self._db.commit()
        return False
