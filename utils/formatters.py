"""
Formatting helpers for display strings.
"""

from datetime import datetime, date
from utils.constants import DATE_FORMAT, DISPLAY_DATE_FORMAT


def format_gb(value: float | None, decimals: int = 2) -> str:
    """Format a GB value for display."""
    if value is None:
        return "—"
    return f"{value:,.{decimals}f} GB"


def format_percentage(value: float | None, decimals: int = 1) -> str:
    """Format a percentage for display."""
    if value is None:
        return "—"
    return f"{value:,.{decimals}f}%"


def format_date_display(date_str: str) -> str:
    """Convert YYYY-MM-DD to '18 Jun 2026' format."""
    try:
        dt = datetime.strptime(date_str, DATE_FORMAT)
        return dt.strftime(DISPLAY_DATE_FORMAT)
    except (ValueError, TypeError):
        return date_str


def format_date_iso(dt: date | datetime) -> str:
    """Format a date/datetime to ISO string."""
    return dt.strftime(DATE_FORMAT)


def format_days(days: float | None) -> str:
    """Format days remaining for display."""
    if days is None:
        return "—"
    if days < 1:
        return "< 1 day"
    return f"{int(days)} day{'s' if int(days) != 1 else ''}"


def format_burn_rate(avg_daily: float, total_capacity: float) -> str:
    """
    Classify burn rate based on average daily usage vs total capacity.
    Returns 'Slow', 'Normal', or 'Heavy'.
    """
    if total_capacity <= 0:
        return "—"

    # Calculate expected daily budget (capacity / 30)
    daily_budget = total_capacity / 30.0

    ratio = avg_daily / daily_budget
    if ratio < 0.7:
        return "🟢 Slow"
    elif ratio < 1.3:
        return "🟡 Normal"
    else:
        return "🔴 Heavy"


def truncate_text(text: str, max_len: int = 50) -> str:
    """Truncate text with ellipsis."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."
