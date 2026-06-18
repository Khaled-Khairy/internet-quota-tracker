"""
Input validation helpers.
"""

from datetime import datetime
from utils.constants import DATE_FORMAT


def validate_remaining(value: str, total_capacity: float) -> tuple[bool, str, float]:
    """
    Validate a remaining-quota input string.
    Returns (is_valid, error_message, parsed_value).
    """
    try:
        v = float(value.strip())
    except (ValueError, AttributeError):
        return False, "Please enter a valid number.", 0.0

    if v < 0:
        return False, "Remaining quota cannot be negative.", 0.0

    if v > total_capacity:
        return (
            False,
            f"Remaining ({v:.2f} GB) cannot exceed total capacity ({total_capacity:.2f} GB).",
            0.0,
        )

    return True, "", v


def validate_date(date_str: str) -> tuple[bool, str, str]:
    """
    Validate a date string in YYYY-MM-DD format.
    Returns (is_valid, error_message, normalized_date).
    """
    try:
        dt = datetime.strptime(date_str.strip(), DATE_FORMAT)
        return True, "", dt.strftime(DATE_FORMAT)
    except ValueError:
        return False, "Invalid date format. Use YYYY-MM-DD.", ""


def validate_positive_float(value: str, field_name: str = "Value") -> tuple[bool, str, float]:
    """
    Validate that the input is a positive float.
    Returns (is_valid, error_message, parsed_value).
    """
    try:
        v = float(value.strip())
    except (ValueError, AttributeError):
        return False, f"{field_name} must be a valid number.", 0.0

    if v <= 0:
        return False, f"{field_name} must be greater than zero.", 0.0

    return True, "", v


def validate_reset_day(value: str) -> tuple[bool, str, int]:
    """
    Validate reset day (1-28).
    Returns (is_valid, error_message, parsed_value).
    """
    try:
        d = int(value.strip())
    except (ValueError, AttributeError):
        return False, "Reset day must be a whole number.", 0

    if d < 1 or d > 28:
        return False, "Reset day must be between 1 and 28.", 0

    return True, "", d


def validate_not_empty(value: str, field_name: str = "Field") -> tuple[bool, str]:
    """Validate that a string is not empty."""
    if not value or not value.strip():
        return False, f"{field_name} cannot be empty."
    return True, ""
