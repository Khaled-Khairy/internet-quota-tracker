"""
Prediction & forecasting service.
Uses moving averages to predict future usage and quota depletion.
"""

from datetime import datetime, timedelta
from database.connection import DatabaseManager
from models.quota_type import QuotaType
from utils.constants import DATE_FORMAT, MA_SHORT, MA_LONG


class PredictionService:
    """Provides usage predictions and forecasting."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get_days_until_depletion(
        self, quota_type: QuotaType, remaining: float
    ) -> float | None:
        """
        Predict how many days until quota runs out.
        Uses 7-day moving average of daily usage.
        """
        avg = self._get_moving_average(quota_type.id, MA_SHORT)
        if avg is None or avg <= 0:
            return None
        return round(remaining / avg, 1)

    def get_days_until_reset(self, quota_type: QuotaType) -> int:
        """Calculate days until the next quota reset date."""
        today = datetime.now()
        reset_day = quota_type.reset_day

        # Build next reset date
        if today.day >= reset_day:
            # Reset is next month
            if today.month == 12:
                next_reset = today.replace(year=today.year + 1, month=1, day=reset_day)
            else:
                next_reset = today.replace(month=today.month + 1, day=reset_day)
        else:
            next_reset = today.replace(day=reset_day)

        return (next_reset - today).days

    def will_quota_last(
        self, quota_type: QuotaType, remaining: float
    ) -> dict:
        """
        Predict whether quota will last until reset date.
        Returns dict with 'will_last', 'days_until_depletion',
        'days_until_reset', 'predicted_usage', 'deficit'.
        """
        days_until_reset = self.get_days_until_reset(quota_type)
        days_until_depletion = self.get_days_until_depletion(quota_type, remaining)
        avg = self._get_moving_average(quota_type.id, MA_SHORT)

        predicted_usage = round(avg * days_until_reset, 2) if avg else 0.0
        deficit = round(predicted_usage - remaining, 2) if predicted_usage > 0 else 0.0

        will_last = True
        if days_until_depletion is not None:
            will_last = days_until_depletion >= days_until_reset

        return {
            "will_last": will_last,
            "days_until_depletion": days_until_depletion,
            "days_until_reset": days_until_reset,
            "predicted_usage": predicted_usage,
            "deficit": max(deficit, 0),
            "avg_daily": round(avg, 2) if avg else 0.0,
        }

    def get_forecast(
        self, quota_type_id: int, days: int = 7
    ) -> list[dict[str, float | str]]:
        """
        Forecast usage for the next N days using weighted moving average.
        Returns list of {'date': ..., 'predicted_usage': ..., 'predicted_remaining': ...}
        """
        avg_short = self._get_moving_average(quota_type_id, MA_SHORT)
        avg_long = self._get_moving_average(quota_type_id, MA_LONG)

        if avg_short is None:
            return []

        # Weighted blend: 70% short-term, 30% long-term
        if avg_long is not None:
            avg = 0.7 * avg_short + 0.3 * avg_long
        else:
            avg = avg_short

        # Get current remaining
        row = self._db.fetch_one(
            """SELECT remaining FROM daily_records
               WHERE quota_type_id = ? ORDER BY record_date DESC LIMIT 1""",
            (quota_type_id,),
        )
        if not row:
            return []

        current_remaining = float(row["remaining"])
        forecasts: list[dict[str, float | str]] = []
        today = datetime.now()

        for i in range(1, days + 1):
            forecast_date = today + timedelta(days=i)
            predicted_remaining = max(current_remaining - avg * i, 0)
            forecasts.append({
                "date": forecast_date.strftime(DATE_FORMAT),
                "predicted_usage": round(avg, 2),
                "predicted_remaining": round(predicted_remaining, 2),
                "cumulative_usage": round(avg * i, 2),
            })

        return forecasts

    def get_burn_rate(self, quota_type: QuotaType, remaining: float) -> str:
        """
        Classify the current burn rate as Slow, Normal, or Heavy.
        Based on comparison with the quota's daily budget (capacity / 30).
        """
        avg = self._get_moving_average(quota_type.id, MA_SHORT)
        if avg is None or avg <= 0:
            return "—"

        daily_budget = quota_type.total_capacity / 30.0
        if daily_budget <= 0:
            return "—"

        ratio = avg / daily_budget
        if ratio < 0.7:
            return "🟢 Slow"
        elif ratio < 1.3:
            return "🟡 Normal"
        else:
            return "🔴 Heavy"

    def get_moving_average_series(
        self, quota_type_id: int, window: int = 7, days: int = 60
    ) -> list[dict]:
        """
        Calculate moving average series for charting.
        Returns list of {'date': ..., 'ma': ...}.
        """
        end = datetime.now().strftime(DATE_FORMAT)
        start = (datetime.now() - timedelta(days=days + window)).strftime(DATE_FORMAT)

        rows = self._db.fetch_all(
            """SELECT record_date, daily_usage
               FROM daily_records
               WHERE quota_type_id = ? AND record_date >= ? AND record_date <= ?
               ORDER BY record_date ASC""",
            (quota_type_id, start, end),
        )

        usages = [
            (row["record_date"], float(row["daily_usage"]) if row["daily_usage"] else 0.0)
            for row in rows
        ]

        results: list[dict] = []
        for i in range(window, len(usages)):
            window_vals = [u[1] for u in usages[i - window : i]]
            ma = sum(window_vals) / len(window_vals) if window_vals else 0
            results.append({
                "date": usages[i][0],
                "ma": round(ma, 2),
            })

        return results

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _get_moving_average(
        self, quota_type_id: int, window: int
    ) -> float | None:
        """Calculate the moving average of daily usage over the last N records."""
        rows = self._db.fetch_all(
            """SELECT daily_usage FROM daily_records
               WHERE quota_type_id = ? AND daily_usage IS NOT NULL AND daily_usage > 0
               ORDER BY record_date DESC LIMIT ?""",
            (quota_type_id, window),
        )
        if not rows:
            return None

        values = [float(r["daily_usage"]) for r in rows]
        return sum(values) / len(values)
