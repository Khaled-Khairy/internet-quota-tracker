"""
Dashboard page — main overview with stat cards, progress bars, and quick stats.
"""

import customtkinter as ctk
from datetime import datetime, timedelta

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from ui.components.stat_card import StatCard
from ui.components.progress_ring import ProgressRing, ProgressBar
from ui.components.alert_banner import AlertBanner
from utils.formatters import format_gb, format_percentage, format_days, format_burn_rate
from utils.constants import DATE_FORMAT


class DashboardPage(ctk.CTkFrame):
    """Main dashboard with overview cards, progress, and alerts."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)

        super().__init__(parent, fg_color=self._palette.bg_primary)

        self._build()

    def _build(self) -> None:
        """Build the dashboard layout."""
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=self._palette.bg_tertiary,
        )
        scroll.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        header = ctk.CTkFrame(scroll, fg_color="transparent")
        header.pack(fill="x", pady=(0, PADDING["lg"]))

        ctk.CTkLabel(
            header,
            text="📊 Dashboard",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(side="left")

        # Current date & profile
        profile = self._app.profile_service.get_by_id(self._app.get_active_profile_id())
        profile_name = profile.name if profile else "—"

        ctk.CTkLabel(
            header,
            text=f"📅 {datetime.now().strftime('%d %b %Y')}  •  🏢 {profile_name}",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_muted,
            anchor="e",
        ).pack(side="right")

        # Alerts
        self._build_alerts(scroll)

        # Quota cards
        quotas = self._app.get_active_quotas()
        if not quotas:
            ctk.CTkLabel(
                scroll,
                text="No quotas configured. Go to Settings to add quota types.",
                font=(FONT_FAMILY, FONT_SIZES["md"]),
                text_color=self._palette.text_secondary,
            ).pack(pady=PADDING["2xl"])
            return

        # Stat cards row
        cards_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        cards_frame.pack(fill="x", pady=(0, PADDING["lg"]))

        for i, qt in enumerate(quotas):
            cards_frame.grid_columnconfigure(i * 2, weight=1)
            cards_frame.grid_columnconfigure(i * 2 + 1, weight=1)

        col = 0
        for qt in quotas:
            latest = self._app.record_service.get_latest_record(qt.id)
            remaining = latest.remaining if latest else qt.total_capacity
            used = qt.total_capacity - remaining
            pct_used = (used / qt.total_capacity * 100) if qt.total_capacity > 0 else 0

            # Remaining card
            StatCard(
                cards_frame,
                label=f"{qt.name} Remaining",
                value=format_gb(remaining),
                subtitle=f"of {format_gb(qt.total_capacity)}",
                icon="📦",
                accent_color=self._palette.accent_success if pct_used < 75 else self._palette.accent_warning,
                theme=self._app.theme,
            ).grid(row=0, column=col, padx=PADDING["sm"], pady=PADDING["sm"], sticky="nsew")

            # Used card
            StatCard(
                cards_frame,
                label=f"{qt.name} Used",
                value=format_gb(used),
                subtitle=format_percentage(pct_used) + " consumed",
                icon="🔥",
                accent_color=self._palette.accent_danger if pct_used > 90 else self._palette.accent_primary,
                theme=self._app.theme,
            ).grid(row=0, column=col + 1, padx=PADDING["sm"], pady=PADDING["sm"], sticky="nsew")

            col += 2

        # Progress bars section
        progress_section = ctk.CTkFrame(scroll, fg_color=self._palette.bg_card, corner_radius=RADIUS["lg"])
        progress_section.pack(fill="x", pady=(0, PADDING["lg"]))

        progress_inner = ctk.CTkFrame(progress_section, fg_color="transparent")
        progress_inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            progress_inner,
            text="Quota Usage",
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x", pady=(0, PADDING["md"]))

        for qt in quotas:
            latest = self._app.record_service.get_latest_record(qt.id)
            remaining = latest.remaining if latest else qt.total_capacity
            used = qt.total_capacity - remaining
            pct = (used / qt.total_capacity * 100) if qt.total_capacity > 0 else 0

            ProgressBar(
                progress_inner,
                label=f"{qt.name} — {format_gb(remaining)} remaining",
                percentage=pct,
                theme=self._app.theme,
                height=20,
            ).pack(fill="x", pady=PADDING["sm"])

        # Stats section
        stats_section = ctk.CTkFrame(scroll, fg_color="transparent")
        stats_section.pack(fill="x", pady=(0, PADDING["lg"]))

        # Row of stat sections
        stats_section.grid_columnconfigure(0, weight=1)
        stats_section.grid_columnconfigure(1, weight=1)
        stats_section.grid_columnconfigure(2, weight=1)

        # Today's usage
        today_str = datetime.now().strftime(DATE_FORMAT)
        week_start = (datetime.now() - timedelta(days=7)).strftime(DATE_FORMAT)
        month_start = datetime.now().replace(day=1).strftime(DATE_FORMAT)

        for col_idx, (title, icon, date_range) in enumerate([
            ("Today's Usage", "📅", (today_str, today_str)),
            ("This Week", "📆", (week_start, today_str)),
            ("This Month", "🗓️", (month_start, today_str)),
        ]):
            card = ctk.CTkFrame(
                stats_section,
                fg_color=self._palette.bg_card,
                corner_radius=RADIUS["lg"],
                border_width=1,
                border_color=self._palette.border_primary,
            )
            card.grid(row=0, column=col_idx, padx=PADDING["sm"], pady=PADDING["sm"], sticky="nsew")

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(fill="both", expand=True, padx=PADDING["lg"], pady=PADDING["lg"])

            ctk.CTkLabel(
                inner,
                text=f"{icon} {title}",
                font=(FONT_FAMILY, FONT_SIZES["sm"], "bold"),
                text_color=self._palette.text_muted,
                anchor="w",
            ).pack(fill="x")

            for qt in quotas:
                usage = self._app.record_service.get_total_usage(
                    qt.id, date_range[0], date_range[1]
                )
                ctk.CTkLabel(
                    inner,
                    text=f"{qt.name}: {format_gb(usage)}",
                    font=(FONT_FAMILY, FONT_SIZES["md"]),
                    text_color=self._palette.text_primary,
                    anchor="w",
                ).pack(fill="x", pady=(PADDING["xs"], 0))

        # Predictions row
        pred_section = ctk.CTkFrame(scroll, fg_color=self._palette.bg_card, corner_radius=RADIUS["lg"])
        pred_section.pack(fill="x", pady=(0, PADDING["lg"]))

        pred_inner = ctk.CTkFrame(pred_section, fg_color="transparent")
        pred_inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            pred_inner,
            text="🔮 Predictions & Burn Rate",
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x", pady=(0, PADDING["md"]))

        pred_grid = ctk.CTkFrame(pred_inner, fg_color="transparent")
        pred_grid.pack(fill="x")

        for i, qt in enumerate(quotas):
            pred_grid.grid_columnconfigure(i, weight=1)
            latest = self._app.record_service.get_latest_record(qt.id)
            remaining = latest.remaining if latest else qt.total_capacity

            prediction = self._app.prediction_service.will_quota_last(qt, remaining)
            burn = self._app.prediction_service.get_burn_rate(qt, remaining)
            days_reset = prediction["days_until_reset"]

            info_frame = ctk.CTkFrame(pred_grid, fg_color="transparent")
            info_frame.grid(row=0, column=i, padx=PADDING["md"], sticky="nsew")

            ctk.CTkLabel(
                info_frame,
                text=qt.name,
                font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
                text_color=self._palette.accent_primary,
                anchor="w",
            ).pack(fill="x")

            details = [
                f"⏳ Reset in: {days_reset} days",
                f"🔥 Burn rate: {burn}",
                f"📊 Avg daily: {format_gb(prediction['avg_daily'])}",
            ]

            if prediction["days_until_depletion"] is not None:
                details.append(f"💀 Runs out in: {format_days(prediction['days_until_depletion'])}")

            status = "✅ Will last" if prediction["will_last"] else "⚠️ Won't last!"
            status_color = self._palette.accent_success if prediction["will_last"] else self._palette.accent_danger
            details.append(f"Status: {status}")

            for detail in details:
                color = status_color if "Status:" in detail else self._palette.text_secondary
                ctk.CTkLabel(
                    info_frame,
                    text=detail,
                    font=(FONT_FAMILY, FONT_SIZES["sm"]),
                    text_color=color,
                    anchor="w",
                ).pack(fill="x", pady=1)

    def _build_alerts(self, parent) -> None:
        """Check and display threshold alerts."""
        quotas = self._app.get_active_quotas()
        for qt in quotas:
            latest = self._app.record_service.get_latest_record(qt.id)
            if not latest:
                continue

            alert = self._app.alert_service.get_highest_alert(qt, latest.remaining)
            if alert and alert["level"] >= 75:
                level = "danger" if alert["level"] >= 90 else "warning"
                AlertBanner(
                    parent,
                    message=str(alert["message"]),
                    level=level,
                    theme=self._app.theme,
                ).pack(fill="x", pady=(0, PADDING["sm"]))
