"""
Internet Quota Tracker — Application Entry Point.

A desktop application for tracking internet consumption across
Egyptian ISP quota buckets (Main, PS, etc.).

Usage:
    python main.py
"""

import sys
import os

# Ensure the package root is on sys.path so imports work correctly
# regardless of the working directory.
APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)


def main() -> None:
    """Initialize and launch the application."""
    from ui.app import App

    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
