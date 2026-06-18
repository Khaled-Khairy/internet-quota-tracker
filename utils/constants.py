"""
Application-wide constants.
"""

APP_NAME: str = "Internet Quota Tracker"
APP_VERSION: str = "1.0.0"
DB_FILE: str = "quota_tracker.db"

# Default Egyptian ISPs
DEFAULT_ISPS: list[str] = ["WE", "Orange", "Vodafone", "Etisalat"]

# Quota units
UNIT_GB: str = "GB"
UNIT_MB: str = "MB"

# Threshold percentages
THRESHOLDS: list[int] = [25, 50, 75, 90, 95]

# Burn rate categories
BURN_RATE_SLOW: str = "Slow"
BURN_RATE_NORMAL: str = "Normal"
BURN_RATE_HEAVY: str = "Heavy"

# Date formats
DATE_FORMAT: str = "%Y-%m-%d"
DATETIME_FORMAT: str = "%Y-%m-%d %H:%M:%S"
DISPLAY_DATE_FORMAT: str = "%d %b %Y"

# Backup
BACKUP_DIR: str = "backup"
BACKUP_EXT: str = ".db"

# Chart colors — vibrant palette
CHART_COLORS: list[str] = [
    "#6C63FF",  # Primary purple
    "#FF6584",  # Coral pink
    "#43E97B",  # Mint green
    "#F7971E",  # Amber
    "#00C9FF",  # Cyan
    "#FC5C7D",  # Rose
    "#6A82FB",  # Periwinkle
    "#FFD93D",  # Gold
]

# Moving average windows
MA_SHORT: int = 7
MA_LONG: int = 30

# Page names for navigation
PAGE_DASHBOARD: str = "dashboard"
PAGE_RECORD: str = "record"
PAGE_HISTORY: str = "history"
PAGE_CHARTS: str = "charts"
PAGE_ANALYTICS: str = "analytics"
PAGE_PREDICTIONS: str = "predictions"
PAGE_REPORTS: str = "reports"
PAGE_SETTINGS: str = "settings"
PAGE_IMPORT: str = "import"

# Navigation items: (display_name, page_key, icon_unicode)
NAV_ITEMS: list[tuple[str, str, str]] = [
    ("Dashboard", PAGE_DASHBOARD, "📊"),
    ("Record", PAGE_RECORD, "📝"),
    ("History", PAGE_HISTORY, "📋"),
    ("Charts", PAGE_CHARTS, "📈"),
    ("Analytics", PAGE_ANALYTICS, "🔍"),
    ("Predictions", PAGE_PREDICTIONS, "🔮"),
    ("Reports", PAGE_REPORTS, "📄"),
    ("Import", PAGE_IMPORT, "📥"),
    ("Settings", PAGE_SETTINGS, "⚙️"),
]
