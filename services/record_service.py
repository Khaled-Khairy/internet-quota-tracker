"""
Daily Record CRUD service with automatic usage calculation.
"""

from datetime import datetime, timedelta, date
from typing import Optional

from database.connection import DatabaseManager
from models.daily_record import DailyRecord
from models.quota_type import QuotaType
from utils.constants import DATE_FORMAT


class RecordService:
    """Manages daily quota records and calculates usage automatically."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def add_record(
        self,
        quota_type_id: int,
        record_date: str,
        remaining: float,
        notes: str | None = None,
        quota_type: QuotaType | None = None,
    ) -> DailyRecord:
        """
        Insert or update a daily record and auto-calculate daily_usage.
        If a record already exists for the same quota+date, it is updated.
        """
        daily_usage = self._calculate_daily_usage(
            quota_type_id, record_date, remaining, quota_type
        )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._db.transaction() as db:
            db.execute(
                """INSERT INTO daily_records
                       (quota_type_id, record_date, remaining, daily_usage, notes, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(quota_type_id, record_date) DO UPDATE SET
                       remaining = excluded.remaining,
                       daily_usage = excluded.daily_usage,
                       notes = excluded.notes,
                       updated_at = excluded.updated_at
                """,
                (quota_type_id, record_date, remaining, daily_usage, notes, now, now),
            )

        # Also recalculate the NEXT day's usage if it exists
        self._recalculate_next_day(quota_type_id, record_date, remaining)

        return self.get_record(quota_type_id, record_date)

    def get_record(self, quota_type_id: int, record_date: str) -> DailyRecord | None:
        """Get a single record by quota type and date."""
        row = self._db.fetch_one(
            "SELECT * FROM daily_records WHERE quota_type_id = ? AND record_date = ?",
            (quota_type_id, record_date),
        )
        return DailyRecord.from_row(row) if row else None

    def get_records_by_quota(
        self,
        quota_type_id: int,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> list[DailyRecord]:
        """Get all records for a quota type, optionally filtered by date range."""
        sql = "SELECT * FROM daily_records WHERE quota_type_id = ?"
        params: list = [quota_type_id]

        if start_date:
            sql += " AND record_date >= ?"
            params.append(start_date)
        if end_date:
            sql += " AND record_date <= ?"
            params.append(end_date)

        sql += " ORDER BY record_date ASC"
        rows = self._db.fetch_all(sql, tuple(params))
        return [DailyRecord.from_row(r) for r in rows]

    def get_all_records(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> list[DailyRecord]:
        """Get all records across all quotas, optionally filtered."""
        sql = "SELECT * FROM daily_records WHERE 1=1"
        params: list = []

        if start_date:
            sql += " AND record_date >= ?"
            params.append(start_date)
        if end_date:
            sql += " AND record_date <= ?"
            params.append(end_date)

        sql += " ORDER BY record_date DESC, quota_type_id ASC"
        rows = self._db.fetch_all(sql, tuple(params))
        return [DailyRecord.from_row(r) for r in rows]

    def get_latest_record(self, quota_type_id: int) -> DailyRecord | None:
        """Get the most recent record for a quota type."""
        row = self._db.fetch_one(
            "SELECT * FROM daily_records WHERE quota_type_id = ? ORDER BY record_date DESC LIMIT 1",
            (quota_type_id,),
        )
        return DailyRecord.from_row(row) if row else None

    def delete_record(self, record_id: int) -> bool:
        """Delete a record by ID."""
        # Get record info before deletion for recalculation
        row = self._db.fetch_one("SELECT * FROM daily_records WHERE id = ?", (record_id,))
        if not row:
            return False

        quota_type_id = row["quota_type_id"]
        record_date = row["record_date"]

        with self._db.transaction() as db:
            db.execute("DELETE FROM daily_records WHERE id = ?", (record_id,))

        # Recalculate the next day after deletion
        next_date = (datetime.strptime(record_date, DATE_FORMAT) + timedelta(days=1)).strftime(DATE_FORMAT)
        next_row = self._db.fetch_one(
            "SELECT * FROM daily_records WHERE quota_type_id = ? AND record_date = ?",
            (quota_type_id, next_date),
        )
        if next_row:
            prev = self._get_previous_record(quota_type_id, next_date)
            if prev:
                usage = prev["remaining"] - next_row["remaining"]
                if usage < 0:
                    usage = None
            else:
                usage = None
            with self._db.transaction() as db:
                db.execute(
                    "UPDATE daily_records SET daily_usage = ? WHERE id = ?",
                    (usage, next_row["id"]),
                )

        return True

    def update_record(
        self,
        record_id: int,
        remaining: float | None = None,
        notes: str | None = None,
        quota_type: QuotaType | None = None,
    ) -> DailyRecord | None:
        """Update a record's remaining value and/or notes."""
        row = self._db.fetch_one("SELECT * FROM daily_records WHERE id = ?", (record_id,))
        if not row:
            return None

        new_remaining = remaining if remaining is not None else row["remaining"]
        new_notes = notes if notes is not None else row["notes"]

        return self.add_record(
            row["quota_type_id"],
            row["record_date"],
            new_remaining,
            new_notes,
            quota_type,
        )

    # ------------------------------------------------------------------
    # Usage Aggregations
    # ------------------------------------------------------------------

    def get_total_usage(
        self, quota_type_id: int, start_date: str, end_date: str
    ) -> float:
        """Sum of daily_usage in a date range."""
        row = self._db.fetch_one(
            """SELECT COALESCE(SUM(daily_usage), 0) as total
               FROM daily_records
               WHERE quota_type_id = ? AND record_date >= ? AND record_date <= ?
                 AND daily_usage IS NOT NULL""",
            (quota_type_id, start_date, end_date),
        )
        return float(row["total"]) if row else 0.0

    def get_average_daily_usage(
        self, quota_type_id: int, start_date: str | None = None, end_date: str | None = None
    ) -> float:
        """Average daily usage over a date range."""
        sql = """SELECT AVG(daily_usage) as avg_usage
                 FROM daily_records
                 WHERE quota_type_id = ? AND daily_usage IS NOT NULL"""
        params: list = [quota_type_id]

        if start_date:
            sql += " AND record_date >= ?"
            params.append(start_date)
        if end_date:
            sql += " AND record_date <= ?"
            params.append(end_date)

        row = self._db.fetch_one(sql, tuple(params))
        return float(row["avg_usage"]) if row and row["avg_usage"] is not None else 0.0

    def get_record_count(self, quota_type_id: int) -> int:
        """Total number of records for a quota type."""
        row = self._db.fetch_one(
            "SELECT COUNT(*) as cnt FROM daily_records WHERE quota_type_id = ?",
            (quota_type_id,),
        )
        return int(row["cnt"]) if row else 0

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _calculate_daily_usage(
        self,
        quota_type_id: int,
        record_date: str,
        remaining: float,
        quota_type: QuotaType | None = None,
    ) -> float | None:
        """
        Calculate daily usage by comparing with the previous day's remaining.
        Handles quota resets when remaining increases.
        """
        prev = self._get_previous_record(quota_type_id, record_date)
        if prev is None:
            return None

        prev_remaining = prev["remaining"]
        usage = prev_remaining - remaining

        if usage < 0:
            # Remaining went UP — likely a quota reset
            if quota_type and quota_type.total_capacity > 0:
                usage = quota_type.total_capacity - remaining
                if usage < 0:
                    usage = 0.0
            else:
                # Without knowing total capacity, we can't calculate
                return None

        return round(usage, 4)

    def _get_previous_record(self, quota_type_id: int, record_date: str):
        """Get the record immediately before the given date."""
        return self._db.fetch_one(
            """SELECT * FROM daily_records
               WHERE quota_type_id = ? AND record_date < ?
               ORDER BY record_date DESC LIMIT 1""",
            (quota_type_id, record_date),
        )

    def _recalculate_next_day(
        self, quota_type_id: int, record_date: str, remaining: float
    ) -> None:
        """If a record exists for the day after record_date, recalculate its usage."""
        next_date = (
            datetime.strptime(record_date, DATE_FORMAT) + timedelta(days=1)
        ).strftime(DATE_FORMAT)

        next_row = self._db.fetch_one(
            "SELECT * FROM daily_records WHERE quota_type_id = ? AND record_date = ?",
            (quota_type_id, next_date),
        )
        if next_row:
            usage = remaining - next_row["remaining"]
            if usage < 0:
                usage = None  # Reset scenario — needs quota_type info
            with self._db.transaction() as db:
                db.execute(
                    "UPDATE daily_records SET daily_usage = ? WHERE id = ?",
                    (usage, next_row["id"]),
                )
