"""
Analytics service — advanced aggregations, weekday analysis, heatmap data.
"""

from datetime import datetime, timedelta
from collections import defaultdict

from database.connection import DatabaseManager
from utils.constants import DATE_FORMAT


class AnalyticsService:
    """Provides advanced analytics and data aggregations."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    # ------------------------------------------------------------------
    # Usage summaries
    # ------------------------------------------------------------------

    def get_daily_usage_series(
        self, quota_type_id: int, days: int = 30
    ) -> list[dict[str, float | str]]:
        """Return daily usage for the last N days."""
        end = datetime.now().strftime(DATE_FORMAT)
        start = (datetime.now() - timedelta(days=days)).strftime(DATE_FORMAT)
        rows = self._db.fetch_all(
            """SELECT record_date, daily_usage, remaining
               FROM daily_records
               WHERE quota_type_id = ? AND record_date >= ? AND record_date <= ?
               ORDER BY record_date ASC""",
            (quota_type_id, start, end),
        )
        return [
            {
                "date": row["record_date"],
                "usage": row["daily_usage"] if row["daily_usage"] is not None else 0.0,
                "remaining": row["remaining"],
            }
            for row in rows
        ]

    def get_weekly_usage(self, quota_type_id: int, weeks: int = 12) -> list[dict]:
        """Aggregate usage by week for the last N weeks."""
        end = datetime.now()
        results: list[dict] = []

        for i in range(weeks):
            week_end = end - timedelta(weeks=i)
            week_start = week_end - timedelta(days=6)
            start_str = week_start.strftime(DATE_FORMAT)
            end_str = week_end.strftime(DATE_FORMAT)

            row = self._db.fetch_one(
                """SELECT COALESCE(SUM(daily_usage), 0) as total,
                          COUNT(*) as days
                   FROM daily_records
                   WHERE quota_type_id = ? AND record_date >= ? AND record_date <= ?
                     AND daily_usage IS NOT NULL""",
                (quota_type_id, start_str, end_str),
            )
            results.append({
                "week_start": start_str,
                "week_end": end_str,
                "label": f"W{weeks - i}",
                "total": float(row["total"]) if row else 0.0,
                "days": int(row["days"]) if row else 0,
            })

        results.reverse()
        return results

    def get_monthly_usage(self, quota_type_id: int, months: int = 6) -> list[dict]:
        """Aggregate usage by month."""
        rows = self._db.fetch_all(
            """SELECT strftime('%Y-%m', record_date) as month,
                      COALESCE(SUM(daily_usage), 0) as total,
                      COUNT(*) as days,
                      AVG(daily_usage) as avg_daily
               FROM daily_records
               WHERE quota_type_id = ? AND daily_usage IS NOT NULL
               GROUP BY month
               ORDER BY month DESC
               LIMIT ?""",
            (quota_type_id, months),
        )
        results = [
            {
                "month": row["month"],
                "total": round(float(row["total"]), 2),
                "days": int(row["days"]),
                "avg_daily": round(float(row["avg_daily"]), 2) if row["avg_daily"] else 0.0,
            }
            for row in rows
        ]
        results.reverse()
        return results

    # ------------------------------------------------------------------
    # Advanced analytics
    # ------------------------------------------------------------------

    def get_highest_usage_day(self, quota_type_id: int) -> dict | None:
        """Find the day with highest usage."""
        row = self._db.fetch_one(
            """SELECT record_date, daily_usage
               FROM daily_records
               WHERE quota_type_id = ? AND daily_usage IS NOT NULL
               ORDER BY daily_usage DESC LIMIT 1""",
            (quota_type_id,),
        )
        if row:
            return {"date": row["record_date"], "usage": float(row["daily_usage"])}
        return None

    def get_lowest_usage_day(self, quota_type_id: int) -> dict | None:
        """Find the day with lowest usage (> 0)."""
        row = self._db.fetch_one(
            """SELECT record_date, daily_usage
               FROM daily_records
               WHERE quota_type_id = ? AND daily_usage IS NOT NULL AND daily_usage > 0
               ORDER BY daily_usage ASC LIMIT 1""",
            (quota_type_id,),
        )
        if row:
            return {"date": row["record_date"], "usage": float(row["daily_usage"])}
        return None

    def get_weekday_analysis(self, quota_type_id: int) -> list[dict]:
        """
        Average usage per weekday.
        Returns list of {'weekday': 'Monday', 'avg_usage': 4.5, 'day_num': 0}.
        """
        rows = self._db.fetch_all(
            """SELECT
                   CAST(strftime('%w', record_date) AS INTEGER) as day_num,
                   AVG(daily_usage) as avg_usage,
                   COUNT(*) as count
               FROM daily_records
               WHERE quota_type_id = ? AND daily_usage IS NOT NULL
               GROUP BY day_num
               ORDER BY day_num""",
            (quota_type_id,),
        )
        day_names = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        return [
            {
                "weekday": day_names[int(row["day_num"])],
                "day_num": int(row["day_num"]),
                "avg_usage": round(float(row["avg_usage"]), 2),
                "count": int(row["count"]),
            }
            for row in rows
        ]

    def get_heatmap_data(self, quota_type_id: int, days: int = 365) -> dict[str, float]:
        """
        Return usage data for a GitHub-style heatmap.
        Returns dict mapping 'YYYY-MM-DD' -> daily_usage.
        """
        end = datetime.now().strftime(DATE_FORMAT)
        start = (datetime.now() - timedelta(days=days)).strftime(DATE_FORMAT)

        rows = self._db.fetch_all(
            """SELECT record_date, daily_usage
               FROM daily_records
               WHERE quota_type_id = ? AND record_date >= ? AND record_date <= ?
               ORDER BY record_date ASC""",
            (quota_type_id, start, end),
        )
        return {
            row["record_date"]: float(row["daily_usage"]) if row["daily_usage"] else 0.0
            for row in rows
        }

    def get_monthly_comparison(self, quota_type_id: int) -> dict:
        """
        Compare current month vs previous month usage.
        Returns dict with 'current', 'previous', 'change_pct'.
        """
        now = datetime.now()

        # Current month
        curr_start = now.replace(day=1).strftime(DATE_FORMAT)
        curr_end = now.strftime(DATE_FORMAT)
        curr_row = self._db.fetch_one(
            """SELECT COALESCE(SUM(daily_usage), 0) as total
               FROM daily_records
               WHERE quota_type_id = ? AND record_date >= ? AND record_date <= ?
                 AND daily_usage IS NOT NULL""",
            (quota_type_id, curr_start, curr_end),
        )

        # Previous month
        prev_end = (now.replace(day=1) - timedelta(days=1))
        prev_start = prev_end.replace(day=1).strftime(DATE_FORMAT)
        prev_end_str = prev_end.strftime(DATE_FORMAT)
        prev_row = self._db.fetch_one(
            """SELECT COALESCE(SUM(daily_usage), 0) as total
               FROM daily_records
               WHERE quota_type_id = ? AND record_date >= ? AND record_date <= ?
                 AND daily_usage IS NOT NULL""",
            (quota_type_id, prev_start, prev_end_str),
        )

        current = float(curr_row["total"]) if curr_row else 0.0
        previous = float(prev_row["total"]) if prev_row else 0.0

        if previous > 0:
            change_pct = ((current - previous) / previous) * 100
        else:
            change_pct = 0.0

        return {
            "current_month": round(current, 2),
            "previous_month": round(previous, 2),
            "change_pct": round(change_pct, 1),
            "change_direction": "up" if change_pct > 0 else "down" if change_pct < 0 else "same",
        }

    def get_overall_stats(self, quota_type_id: int) -> dict:
        """Get comprehensive stats for a quota type."""
        row = self._db.fetch_one(
            """SELECT
                   COUNT(*) as total_records,
                   COALESCE(SUM(daily_usage), 0) as total_usage,
                   COALESCE(AVG(daily_usage), 0) as avg_daily,
                   COALESCE(MAX(daily_usage), 0) as max_daily,
                   COALESCE(MIN(CASE WHEN daily_usage > 0 THEN daily_usage END), 0) as min_daily
               FROM daily_records
               WHERE quota_type_id = ? AND daily_usage IS NOT NULL""",
            (quota_type_id,),
        )
        return {
            "total_records": int(row["total_records"]) if row else 0,
            "total_usage": round(float(row["total_usage"]), 2) if row else 0.0,
            "avg_daily": round(float(row["avg_daily"]), 2) if row else 0.0,
            "max_daily": round(float(row["max_daily"]), 2) if row else 0.0,
            "min_daily": round(float(row["min_daily"]), 2) if row else 0.0,
        }
