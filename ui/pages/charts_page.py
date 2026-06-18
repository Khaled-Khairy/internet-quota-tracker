"""
Charts page — Matplotlib line/bar charts for daily, weekly, monthly usage trends.
"""

import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib
matplotlib.use("Agg")

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from ui.components.date_range_picker import DateRangePicker
from utils.constants import CHART_COLORS


class ChartsPage(ctk.CTkFrame):
    """Charts page with daily/weekly/monthly usage trend charts."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)

        self._chart_canvas = None
        self._build()

    def _build(self) -> None:
        """Build the charts page."""
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        ctk.CTkLabel(
            container,
            text="📈 Charts",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x", pady=(0, PADDING["md"]))

        # Controls
        controls = ctk.CTkFrame(container, fg_color=self._palette.bg_card, corner_radius=RADIUS["md"])
        controls.pack(fill="x", pady=(0, PADDING["md"]))

        ctrl_inner = ctk.CTkFrame(controls, fg_color="transparent")
        ctrl_inner.pack(fill="x", padx=PADDING["md"], pady=PADDING["sm"])

        # Quota selector
        ctk.CTkLabel(
            ctrl_inner, text="Quota:",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
        ).pack(side="left", padx=(0, PADDING["xs"]))

        quotas = self._app.get_active_quotas()
        quota_names = [qt.name for qt in quotas]
        self._quota_selector = ctk.CTkComboBox(
            ctrl_inner,
            values=quota_names if quota_names else ["No quotas"],
            width=160, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            button_color=self._palette.accent_primary,
            dropdown_fg_color=self._palette.bg_secondary,
            dropdown_text_color=self._palette.text_primary,
        )
        if quota_names:
            self._quota_selector.set(quota_names[0])
        self._quota_selector.pack(side="left", padx=(0, PADDING["lg"]))

        # Chart type
        ctk.CTkLabel(
            ctrl_inner, text="View:",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
        ).pack(side="left", padx=(0, PADDING["xs"]))

        self._chart_type = ctk.CTkComboBox(
            ctrl_inner,
            values=["Daily Usage", "Weekly Usage", "Monthly Usage", "Remaining Trend"],
            width=160, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            button_color=self._palette.accent_primary,
            dropdown_fg_color=self._palette.bg_secondary,
            dropdown_text_color=self._palette.text_primary,
        )
        self._chart_type.set("Daily Usage")
        self._chart_type.pack(side="left", padx=(0, PADDING["lg"]))

        ctk.CTkButton(
            ctrl_inner, text="📊 Generate",
            width=100, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"], "bold"),
            fg_color=self._palette.accent_primary,
            hover_color=self._palette.accent_secondary,
            command=self._generate_chart,
        ).pack(side="left")

        # Date range
        self._date_picker = DateRangePicker(
            container, theme=self._app.theme,
        )
        self._date_picker.pack(fill="x", pady=(0, PADDING["md"]))

        # Chart area
        self._chart_frame = ctk.CTkFrame(
            container, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
        )
        self._chart_frame.pack(fill="both", expand=True)

        # Auto-generate first chart
        if quotas:
            self._generate_chart()

    def _generate_chart(self) -> None:
        """Generate the selected chart type."""
        # Clear existing chart
        for w in self._chart_frame.winfo_children():
            w.destroy()

        chart_type = self._chart_type.get()
        quota_name = self._quota_selector.get()
        quotas = self._app.get_active_quotas()
        qt = next((q for q in quotas if q.name == quota_name), None)
        if not qt:
            return

        start_date, end_date = self._date_picker.get_range()

        if chart_type == "Daily Usage":
            self._chart_daily(qt, start_date, end_date)
        elif chart_type == "Weekly Usage":
            self._chart_weekly(qt)
        elif chart_type == "Monthly Usage":
            self._chart_monthly(qt)
        elif chart_type == "Remaining Trend":
            self._chart_remaining(qt, start_date, end_date)

    def _create_figure(self) -> tuple[Figure, any]:
        """Create a styled matplotlib figure."""
        bg = self._palette.chart_bg
        text_color = self._palette.text_primary
        grid_color = self._palette.chart_grid

        fig = Figure(figsize=(10, 5), dpi=100, facecolor=bg)
        ax = fig.add_subplot(111)
        ax.set_facecolor(bg)
        ax.tick_params(colors=text_color, labelsize=9)
        ax.spines["bottom"].set_color(grid_color)
        ax.spines["left"].set_color(grid_color)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.xaxis.label.set_color(text_color)
        ax.yaxis.label.set_color(text_color)
        ax.title.set_color(text_color)
        ax.grid(True, alpha=0.2, color=grid_color)

        return fig, ax

    def _embed_figure(self, fig: Figure) -> None:
        """Embed a matplotlib figure into the chart frame."""
        canvas = FigureCanvasTkAgg(fig, self._chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=PADDING["sm"], pady=PADDING["sm"])

    def _chart_daily(self, qt, start_date: str, end_date: str) -> None:
        """Daily usage bar + line chart."""
        records = self._app.record_service.get_records_by_quota(qt.id, start_date, end_date)
        if not records:
            self._show_empty()
            return

        dates = [r.record_date[-5:] for r in records]  # MM-DD
        usages = [r.daily_usage if r.daily_usage else 0 for r in records]

        fig, ax = self._create_figure()
        ax.bar(dates, usages, color=CHART_COLORS[0], alpha=0.7, label="Daily Usage")
        ax.plot(dates, usages, color=CHART_COLORS[1], linewidth=2, marker="o", markersize=4, label="Trend")
        ax.set_title(f"{qt.name} — Daily Usage", fontsize=14, fontweight="bold")
        ax.set_ylabel("Usage (GB)")

        # Rotate labels
        if len(dates) > 15:
            fig.autofmt_xdate(rotation=45)

        ax.legend(facecolor=self._palette.bg_card, edgecolor=self._palette.border_primary,
                  labelcolor=self._palette.text_primary)
        fig.tight_layout()
        self._embed_figure(fig)

    def _chart_weekly(self, qt) -> None:
        """Weekly usage bar chart."""
        data = self._app.analytics_service.get_weekly_usage(qt.id, weeks=12)
        if not data:
            self._show_empty()
            return

        labels = [d["label"] for d in data]
        totals = [d["total"] for d in data]

        fig, ax = self._create_figure()
        bars = ax.bar(labels, totals, color=CHART_COLORS[2], alpha=0.8)
        ax.set_title(f"{qt.name} — Weekly Usage (Last 12 Weeks)", fontsize=14, fontweight="bold")
        ax.set_ylabel("Usage (GB)")

        # Value labels on bars
        for bar, val in zip(bars, totals):
            if val > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                        f"{val:.1f}", ha="center", va="bottom",
                        color=self._palette.text_secondary, fontsize=8)

        fig.tight_layout()
        self._embed_figure(fig)

    def _chart_monthly(self, qt) -> None:
        """Monthly usage bar chart."""
        data = self._app.analytics_service.get_monthly_usage(qt.id, months=6)
        if not data:
            self._show_empty()
            return

        labels = [d["month"] for d in data]
        totals = [d["total"] for d in data]

        fig, ax = self._create_figure()
        bars = ax.bar(labels, totals, color=CHART_COLORS[3], alpha=0.8)
        ax.set_title(f"{qt.name} — Monthly Usage", fontsize=14, fontweight="bold")
        ax.set_ylabel("Total Usage (GB)")

        for bar, val in zip(bars, totals):
            if val > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                        f"{val:.1f}", ha="center", va="bottom",
                        color=self._palette.text_secondary, fontsize=9)

        fig.tight_layout()
        self._embed_figure(fig)

    def _chart_remaining(self, qt, start_date: str, end_date: str) -> None:
        """Remaining quota trend line chart."""
        records = self._app.record_service.get_records_by_quota(qt.id, start_date, end_date)
        if not records:
            self._show_empty()
            return

        dates = [r.record_date[-5:] for r in records]
        remaining = [r.remaining for r in records]

        fig, ax = self._create_figure()
        ax.fill_between(range(len(dates)), remaining, alpha=0.15, color=CHART_COLORS[0])
        ax.plot(dates, remaining, color=CHART_COLORS[0], linewidth=2.5, marker="o", markersize=4)
        ax.axhline(y=0, color=self._palette.accent_danger, linestyle="--", alpha=0.5, label="Empty")
        ax.set_title(f"{qt.name} — Remaining Quota Trend", fontsize=14, fontweight="bold")
        ax.set_ylabel("Remaining (GB)")

        if len(dates) > 15:
            fig.autofmt_xdate(rotation=45)

        ax.legend(facecolor=self._palette.bg_card, edgecolor=self._palette.border_primary,
                  labelcolor=self._palette.text_primary)
        fig.tight_layout()
        self._embed_figure(fig)

    def _show_empty(self) -> None:
        """Show empty state message."""
        ctk.CTkLabel(
            self._chart_frame,
            text="📭 No data available for this selection.\nStart recording to see charts!",
            font=(FONT_FAMILY, FONT_SIZES["md"]),
            text_color=self._palette.text_muted,
        ).pack(expand=True)
