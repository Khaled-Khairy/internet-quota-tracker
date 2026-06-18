"""
Goal tracking service.
"""

from database.connection import DatabaseManager
from models.goal import Goal
from services.record_service import RecordService
from datetime import datetime, timedelta
from utils.constants import DATE_FORMAT


class GoalService:
    """Manages user-defined consumption goals."""

    def __init__(self, db: DatabaseManager, record_service: RecordService) -> None:
        self._db = db
        self._record_service = record_service

    def get_by_quota(self, quota_type_id: int, active_only: bool = True) -> list[Goal]:
        """Get all goals for a quota type."""
        sql = "SELECT * FROM goals WHERE quota_type_id = ?"
        params: list = [quota_type_id]
        if active_only:
            sql += " AND is_active = 1"
        sql += " ORDER BY created_at DESC"
        rows = self._db.fetch_all(sql, tuple(params))
        return [Goal.from_row(r) for r in rows]

    def get_all(self, active_only: bool = True) -> list[Goal]:
        """Get all goals across all quotas."""
        sql = "SELECT * FROM goals"
        if active_only:
            sql += " WHERE is_active = 1"
        sql += " ORDER BY quota_type_id, created_at DESC"
        rows = self._db.fetch_all(sql)
        return [Goal.from_row(r) for r in rows]

    def get_by_id(self, goal_id: int) -> Goal | None:
        """Get a single goal by ID."""
        row = self._db.fetch_one("SELECT * FROM goals WHERE id = ?", (goal_id,))
        return Goal.from_row(row) if row else None

    def create(
        self,
        quota_type_id: int,
        description: str,
        target_value: float,
        period: str = "daily",
    ) -> Goal:
        """Create a new goal."""
        with self._db.transaction() as db:
            cursor = db.execute(
                """INSERT INTO goals (quota_type_id, description, target_value, period)
                   VALUES (?, ?, ?, ?)""",
                (quota_type_id, description.strip(), target_value, period),
            )
        return self.get_by_id(cursor.lastrowid)

    def update(
        self,
        goal_id: int,
        description: str | None = None,
        target_value: float | None = None,
        period: str | None = None,
        is_active: bool | None = None,
    ) -> Goal | None:
        """Update a goal."""
        current = self.get_by_id(goal_id)
        if not current:
            return None

        with self._db.transaction() as db:
            db.execute(
                """UPDATE goals SET description = ?, target_value = ?,
                       period = ?, is_active = ?
                   WHERE id = ?""",
                (
                    description.strip() if description is not None else current.description,
                    target_value if target_value is not None else current.target_value,
                    period if period is not None else current.period,
                    int(is_active if is_active is not None else current.is_active),
                    goal_id,
                ),
            )
        return self.get_by_id(goal_id)

    def delete(self, goal_id: int) -> bool:
        """Delete a goal."""
        with self._db.transaction() as db:
            cursor = db.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        return cursor.rowcount > 0

    def check_goal(self, goal: Goal) -> dict:
        """
        Check if a goal is being met for the current period.
        Returns dict with 'met', 'actual', 'target', 'period', 'description'.
        """
        today = datetime.now().strftime(DATE_FORMAT)

        if goal.period == "daily":
            actual = self._record_service.get_average_daily_usage(
                goal.quota_type_id,
                start_date=(datetime.now() - timedelta(days=7)).strftime(DATE_FORMAT),
                end_date=today,
            )
        elif goal.period == "weekly":
            start = (datetime.now() - timedelta(days=7)).strftime(DATE_FORMAT)
            actual = self._record_service.get_total_usage(
                goal.quota_type_id, start, today
            )
        elif goal.period == "monthly":
            start = (datetime.now() - timedelta(days=30)).strftime(DATE_FORMAT)
            actual = self._record_service.get_total_usage(
                goal.quota_type_id, start, today
            )
        else:
            actual = 0.0

        return {
            "met": actual <= goal.target_value,
            "actual": round(actual, 2),
            "target": goal.target_value,
            "period": goal.period,
            "description": goal.description,
        }
