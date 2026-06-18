"""
Main application window — sidebar navigation, page routing, and service initialization.
"""

import customtkinter as ctk
from typing import Optional

from database.connection import DatabaseManager
from database.migrations import initialize_database
from services.profile_service import ProfileService
from services.quota_service import QuotaService
from services.record_service import RecordService
from services.settings_service import SettingsService
from services.alert_service import AlertService
from services.backup_service import BackupService
from services.goal_service import GoalService
from services.analytics_service import AnalyticsService
from services.prediction_service import PredictionService
from services.import_service import ImportService
from services.export_service import ExportService

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from utils.constants import (
    APP_NAME, APP_VERSION, NAV_ITEMS,
    PAGE_DASHBOARD, PAGE_RECORD, PAGE_HISTORY, PAGE_CHARTS,
    PAGE_ANALYTICS, PAGE_PREDICTIONS, PAGE_REPORTS, PAGE_SETTINGS, PAGE_IMPORT,
)


class App(ctk.CTk):
    """Root application window with sidebar navigation and page routing."""

    def __init__(self) -> None:
        super().__init__()

        # ----------------------------------------------------------
        # Database & Services
        # ----------------------------------------------------------
        self.db = DatabaseManager()
        initialize_database(self.db)

        self.profile_service = ProfileService(self.db)
        self.quota_service = QuotaService(self.db)
        self.record_service = RecordService(self.db)
        self.settings_service = SettingsService(self.db)
        self.alert_service = AlertService()
        self.backup_service = BackupService(self.db)
        self.goal_service = GoalService(self.db, self.record_service)
        self.analytics_service = AnalyticsService(self.db)
        self.prediction_service = PredictionService(self.db)
        self.import_service = ImportService(self.db, self.record_service, self.quota_service)
        self.export_service = ExportService(self.db, self.quota_service)

        # ----------------------------------------------------------
        # Theme
        # ----------------------------------------------------------
        self._theme = self.settings_service.get_theme()
        ctk.set_appearance_mode(self._theme)
        self._palette = get_palette(self._theme)

        # ----------------------------------------------------------
        # Window setup
        # ----------------------------------------------------------
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1280x800")
        self.minsize(1024, 700)

        # Try to set icon (won't crash if missing)
        try:
            self.iconbitmap(default="")
        except Exception:
            pass

        # ----------------------------------------------------------
        # Auto-backup on startup
        # ----------------------------------------------------------
        settings = self.settings_service.get_all()
        if settings.backup_on_startup:
            try:
                self.backup_service.auto_backup_if_needed()
            except Exception:
                pass

        # ----------------------------------------------------------
        # Layout: sidebar + content
        # ----------------------------------------------------------
        self._build_layout()
        self._current_page: Optional[ctk.CTkFrame] = None
        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        self._pages: dict[str, ctk.CTkFrame] = {}

        self._build_sidebar()
        self.navigate(PAGE_DASHBOARD)

    # ==============================================================
    # Layout
    # ==============================================================

    def _build_layout(self) -> None:
        """Create the root two-column layout."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self._sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=self._palette.sidebar_bg,
            border_width=0,
        )
        self._sidebar.grid(row=0, column=0, sticky="nsw")
        self._sidebar.grid_propagate(False)

        # Content area
        self._content = ctk.CTkFrame(
            self,
            fg_color=self._palette.bg_primary,
            corner_radius=0,
        )
        self._content.grid(row=0, column=1, sticky="nsew")

    def _build_sidebar(self) -> None:
        """Build the sidebar navigation."""
        # Logo / App name
        logo_frame = ctk.CTkFrame(self._sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=PADDING["lg"], pady=(PADDING["xl"], PADDING["lg"]))

        ctk.CTkLabel(
            logo_frame,
            text="🌐",
            font=(FONT_FAMILY, FONT_SIZES["3xl"]),
        ).pack(anchor="w")

        ctk.CTkLabel(
            logo_frame,
            text=APP_NAME,
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x", pady=(PADDING["xs"], 0))

        ctk.CTkLabel(
            logo_frame,
            text=f"v{APP_VERSION}",
            font=(FONT_FAMILY, FONT_SIZES["xs"]),
            text_color=self._palette.text_muted,
            anchor="w",
        ).pack(fill="x")

        # Separator
        sep = ctk.CTkFrame(self._sidebar, fg_color=self._palette.border_primary, height=1)
        sep.pack(fill="x", padx=PADDING["lg"], pady=PADDING["sm"])

        # Nav items
        nav_frame = ctk.CTkFrame(self._sidebar, fg_color="transparent")
        nav_frame.pack(fill="both", expand=True, padx=PADDING["sm"])

        for display_name, page_key, icon in NAV_ITEMS:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {icon}  {display_name}",
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                height=38,
                anchor="w",
                fg_color="transparent",
                text_color=self._palette.sidebar_text,
                hover_color=self._palette.sidebar_hover,
                corner_radius=RADIUS["md"],
                command=lambda pk=page_key: self.navigate(pk),
            )
            btn.pack(fill="x", pady=1)
            self._nav_buttons[page_key] = btn

        # Bottom section: theme toggle
        bottom = ctk.CTkFrame(self._sidebar, fg_color="transparent")
        bottom.pack(fill="x", padx=PADDING["sm"], pady=PADDING["lg"])

        sep2 = ctk.CTkFrame(bottom, fg_color=self._palette.border_primary, height=1)
        sep2.pack(fill="x", pady=PADDING["sm"])

        self._theme_btn = ctk.CTkButton(
            bottom,
            text=f"  {'🌙' if self._theme == 'dark' else '☀️'}  {'Dark' if self._theme == 'dark' else 'Light'} Mode",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            height=38,
            anchor="w",
            fg_color="transparent",
            text_color=self._palette.sidebar_text,
            hover_color=self._palette.sidebar_hover,
            corner_radius=RADIUS["md"],
            command=self._toggle_theme,
        )
        self._theme_btn.pack(fill="x")

    # ==============================================================
    # Navigation
    # ==============================================================

    def navigate(self, page_key: str) -> None:
        """Switch to the specified page."""
        # Update sidebar highlighting
        for key, btn in self._nav_buttons.items():
            if key == page_key:
                btn.configure(
                    fg_color=self._palette.sidebar_active,
                    text_color="#FFFFFF",
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color=self._palette.sidebar_text,
                )

        # Destroy current page
        if self._current_page is not None:
            self._current_page.destroy()

        # Create new page
        page = self._create_page(page_key)
        if page:
            page.pack(fill="both", expand=True)
            self._current_page = page

    def _create_page(self, page_key: str) -> Optional[ctk.CTkFrame]:
        """Lazily create and return the requested page."""
        from ui.pages.dashboard_page import DashboardPage
        from ui.pages.record_page import RecordPage
        from ui.pages.history_page import HistoryPage
        from ui.pages.charts_page import ChartsPage
        from ui.pages.analytics_page import AnalyticsPage
        from ui.pages.predictions_page import PredictionsPage
        from ui.pages.reports_page import ReportsPage
        from ui.pages.settings_page import SettingsPage
        from ui.pages.import_page import ImportPage

        page_map = {
            PAGE_DASHBOARD: DashboardPage,
            PAGE_RECORD: RecordPage,
            PAGE_HISTORY: HistoryPage,
            PAGE_CHARTS: ChartsPage,
            PAGE_ANALYTICS: AnalyticsPage,
            PAGE_PREDICTIONS: PredictionsPage,
            PAGE_REPORTS: ReportsPage,
            PAGE_SETTINGS: SettingsPage,
            PAGE_IMPORT: ImportPage,
        }

        page_class = page_map.get(page_key)
        if page_class:
            return page_class(self._content, self)
        return None

    # ==============================================================
    # Theme
    # ==============================================================

    def _toggle_theme(self) -> None:
        """Toggle between dark and light themes."""
        self._theme = "light" if self._theme == "dark" else "dark"
        self.settings_service.set_theme(self._theme)
        ctk.set_appearance_mode(self._theme)
        self._palette = get_palette(self._theme)

        # Rebuild UI
        self._sidebar.destroy()
        self._content.destroy()
        self._build_layout()
        self._nav_buttons.clear()
        self._build_sidebar()

        # Re-navigate to current page
        self.navigate(PAGE_DASHBOARD)

    @property
    def theme(self) -> str:
        return self._theme

    @property
    def palette(self):
        return self._palette

    def get_active_profile_id(self) -> int:
        """Return the currently active profile ID."""
        return self.settings_service.get_default_profile_id()

    def get_active_quotas(self):
        """Return quota types for the active profile."""
        return self.quota_service.get_by_profile(self.get_active_profile_id())
