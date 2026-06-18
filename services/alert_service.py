"""
Alert service — threshold checking and desktop notifications.
"""

from typing import Optional
from models.quota_type import QuotaType
from models.daily_record import DailyRecord


class AlertService:
    """Checks quota thresholds and sends desktop notifications."""

    def __init__(self) -> None:
        self._notifier_available: bool | None = None

    def check_thresholds(
        self, quota_type: QuotaType, remaining: float
    ) -> list[dict[str, str | int]]:
        """
        Check if remaining quota crosses any warning thresholds.
        Returns list of triggered alerts: [{'level': 90, 'message': '...'}]
        """
        if quota_type.total_capacity <= 0:
            return []

        used = quota_type.total_capacity - remaining
        pct_used = (used / quota_type.total_capacity) * 100.0
        alerts: list[dict[str, str | int]] = []

        for threshold in quota_type.thresholds:
            if pct_used >= threshold:
                alerts.append({
                    "level": threshold,
                    "percentage": round(pct_used, 1),
                    "message": (
                        f"⚠️ {quota_type.name} is {pct_used:.1f}% consumed "
                        f"({remaining:.2f} GB remaining of {quota_type.total_capacity:.0f} GB)."
                    ),
                })

        return alerts

    def get_highest_alert(
        self, quota_type: QuotaType, remaining: float
    ) -> dict[str, str | int] | None:
        """Return only the highest-level triggered alert."""
        alerts = self.check_thresholds(quota_type, remaining)
        if not alerts:
            return None
        return max(alerts, key=lambda a: a["level"])

    def send_notification(self, title: str, message: str) -> bool:
        """
        Send a desktop notification using plyer.
        Returns True if successful, False otherwise.
        """
        try:
            from plyer import notification
            notification.notify(
                title=title,
                message=message,
                app_name="Internet Quota Tracker",
                timeout=10,
            )
            return True
        except Exception:
            return False

    def check_and_notify(
        self, quota_type: QuotaType, remaining: float
    ) -> list[dict[str, str | int]]:
        """
        Check thresholds and send desktop notification for the highest alert.
        Returns all triggered alerts.
        """
        alerts = self.check_thresholds(quota_type, remaining)
        if alerts:
            highest = max(alerts, key=lambda a: a["level"])
            self.send_notification(
                title=f"Quota Warning — {quota_type.name}",
                message=str(highest["message"]),
            )
        return alerts

    @staticmethod
    def get_alert_color(level: int) -> str:
        """Return a color hex code for the given alert level."""
        if level >= 95:
            return "#FF1744"  # Red
        elif level >= 90:
            return "#FF5722"  # Deep Orange
        elif level >= 75:
            return "#FF9800"  # Orange
        elif level >= 50:
            return "#FFC107"  # Amber
        else:
            return "#4CAF50"  # Green

    @staticmethod
    def get_status_color(remaining: float, total_capacity: float) -> str:
        """Return a status color based on remaining percentage."""
        if total_capacity <= 0:
            return "#9E9E9E"
        pct_remaining = (remaining / total_capacity) * 100
        if pct_remaining <= 5:
            return "#FF1744"
        elif pct_remaining <= 10:
            return "#FF5722"
        elif pct_remaining <= 25:
            return "#FF9800"
        elif pct_remaining <= 50:
            return "#FFC107"
        else:
            return "#4CAF50"
