"""
Analytics page — advanced analytics, weekday analysis, heatmap, monthly comparison.
"""

import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from ui.components.stat_card import StatCard
from ui.components.heatmap_widget import HeatmapWidget
from utils.formatters import format_gb, format_date_display
from utils.constants import CHART_COLORS


class AnalyticsPage(ctk.CTkFrame):
    """Advanced analytics with stats, weekday analysis, heatmap, and comparison."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)
        self._build()

    def _build(self) -> None:
        """Build the analytics page."""
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=self._palette.bg_tertiary,
        )
        scroll.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        header = ctk.CTkFrame(scroll, fg_color="transparent")
        header.pack(fill="x", pady=(0, PADDING["md"]))

        ctk.CTkLabel(
            header, text="🔍 Advanced Analytics",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(side="left")

        # Quota selector
        quotas = self._app.get_active_quotas()
        quota_names = [qt.name for qt in quotas]
        self._quota_selector = ctk.CTkComboBox(
            header, values=quota_names if quota_names else ["No quotas"],
            width=160, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            button_color=self._palette.accent_primary,
            dropdown_fg_color=self._palette.bg_secondary,
            dropdown_text_color=self._palette.text_primary,
            command=lambda _: self._refresh(),
        )
        if quota_names:
            self._quota_selector.set(quota_names[0])
        self._quota_selector.pack(side="right")

        # Content container for refresh
        self._content = ctk.CTkFrame(scroll, fg_color="transparent")
        self._content.pack(fill="both", expand=True)

        self._refresh()

    def _refresh(self) -> None:
        """Refresh analytics for selected quota."""
        for w in self._content.winfo_children():
            w.destroy()

        quotas = self._app.get_active_quotas()
        qt_name = self._quota_selector.get()
        qt = next((q for q in quotas if q.name == qt_name), None)
        if not qt:
            return

        # Overall stats cards
        stats = self._app.analytics_service.get_overall_stats(qt.id)
        highest = self._app.analytics_service.get_highest_usage_day(qt.id)
        lowest = self._app.analytics_service.get_lowest_usage_day(qt.id)

        cards = ctk.CTkFrame(self._content, fg_color="transparent")
        cards.pack(fill="x", pady=(0, PADDING["lg"]))
        for i in range(4):
            cards.grid_columnconfigure(i, weight=1)

        StatCard(
            cards, label="Total Records", value=str(stats["total_records"]),
            icon="📊", theme=self._app.theme,
        ).grid(row=0, column=0, padx=PADDING["xs"], sticky="nsew")

        StatCard(
            cards, label="Total Usage", value=format_gb(stats["total_usage"]),
            icon="📈", accent_color=CHART_COLORS[1], theme=self._app.theme,
        ).grid(row=0, column=1, padx=PADDING["xs"], sticky="nsew")

        StatCard(
            cards, label="Avg Daily", value=format_gb(stats["avg_daily"]),
            icon="📉", accent_color=CHART_COLORS[2], theme=self._app.theme,
        ).grid(row=0, column=2, padx=PADDING["xs"], sticky="nsew")

        StatCard(
            cards, label="Max Daily", value=format_gb(stats["max_daily"]),
            subtitle=f"on {highest['date']}" if highest else "",
            icon="🔥", accent_color=CHART_COLORS[3], theme=self._app.theme,
        ).grid(row=0, column=3, padx=PADDING["xs"], sticky="nsew")

        # Monthly comparison
        comparison = self._app.analytics_service.get_monthly_comparison(qt.id)
        comp_frame = ctk.CTkFrame(
            self._content, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
        )
        comp_frame.pack(fill="x", pady=(0, PADDING["lg"]))

        comp_inner = ctk.CTkFrame(comp_frame, fg_color="transparent")
        comp_inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            comp_inner, text="📊 Monthly Comparison",
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["sm"]))

        direction = comparison["change_direction"]
        arrow = "📈" if direction == "up" else "📉" if direction == "down" else "➡️"
        color = self._palette.accent_danger if direction == "up" else self._palette.accent_success

        comp_grid = ctk.CTkFrame(comp_inner, fg_color="transparent")
        comp_grid.pack(fill="x")
        for i in range(3):
            comp_grid.grid_columnconfigure(i, weight=1)

        for col, (label, value) in enumerate([
            ("Previous Month", format_gb(comparison["previous_month"])),
            ("Current Month", format_gb(comparison["current_month"])),
            (f"Change {arrow}", f"{comparison['change_pct']:+.1f}%"),
        ]):
            f = ctk.CTkFrame(comp_grid, fg_color="transparent")
            f.grid(row=0, column=col, padx=PADDING["sm"], sticky="nsew")

            ctk.CTkLabel(f, text=label,
                         font=(FONT_FAMILY, FONT_SIZES["xs"]),
                         text_color=self._palette.text_muted, anchor="w").pack(fill="x")

            text_color = color if col == 2 else self._palette.text_primary
            ctk.CTkLabel(f, text=value,
                         font=(FONT_FAMILY, FONT_SIZES["xl"], "bold"),
                         text_color=text_color, anchor="w").pack(fill="x")

        # Weekday analysis chart
        weekday_data = self._app.analytics_service.get_weekday_analysis(qt.id)
        if weekday_data:
            self._build_weekday_chart(self._content, weekday_data, qt.name)

        # Heatmap
        heatmap_data = self._app.analytics_service.get_heatmap_data(qt.id, days=365)
        if heatmap_data:
            HeatmapWidget(
                self._content, data=heatmap_data, days=365,
                theme=self._app.theme,
            ).pack(fill="x", pady=(0, PADDING["lg"]))

    def _build_weekday_chart(self, parent, data: list[dict], qt_name: str) -> None:
        """Build weekday analysis bar chart."""
        chart_frame = ctk.CTkFrame(
            parent, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
        )
        chart_frame.pack(fill="x", pady=(0, PADDING["lg"]))

        days = [d["weekday"][:3] for d in data]
        avgs = [d["avg_usage"] for d in data]

        # Assign colors: highest gets red, lowest gets green
        max_val = max(avgs) if avgs else 1
        colors = []
        for v in avgs:
            ratio = v / max_val if max_val > 0 else 0
            if ratio > 0.8:
                colors.append(CHART_COLORS[1])  # Hot
            elif ratio > 0.5:
                colors.append(CHART_COLORS[3])  # Warm
            else:
                colors.append(CHART_COLORS[2])  # Cool

        fig = Figure(figsize=(8, 3.5), dpi=100, facecolor=self._palette.chart_bg)
        ax = fig.add_subplot(111)
        ax.set_facecolor(self._palette.chart_bg)
        ax.tick_params(colors=self._palette.text_primary, labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(self._palette.chart_grid)
        ax.spines["left"].set_color(self._palette.chart_grid)
        ax.grid(True, axis="y", alpha=0.2, color=self._palette.chart_grid)

        bars = ax.bar(days, avgs, color=colors, alpha=0.85)
        ax.set_title(f"{qt_name} — Average Usage by Weekday", fontsize=13,
                     fontweight="bold", color=self._palette.text_primary)
        ax.set_ylabel("Avg Usage (GB)", color=self._palette.text_secondary, fontsize=10)

        for bar, val in zip(bars, avgs):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
                    f"{val:.1f}", ha="center", va="bottom",
                    color=self._palette.text_secondary, fontsize=9)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", padx=PADDING["sm"], pady=PADDING["sm"])
