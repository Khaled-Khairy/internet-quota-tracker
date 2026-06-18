"""
Predictions page — forecasting, countdown, and burn rate analysis.
"""

import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from ui.components.stat_card import StatCard
from utils.formatters import format_gb, format_days
from utils.constants import CHART_COLORS


class PredictionsPage(ctk.CTkFrame):
    """Predictions and forecasting with charts and countdown."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)
        self._build()

    def _build(self) -> None:
        """Build the predictions page."""
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=self._palette.bg_tertiary,
        )
        scroll.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        ctk.CTkLabel(
            scroll, text="🔮 Predictions & Forecasting",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["lg"]))

        quotas = self._app.get_active_quotas()
        if not quotas:
            ctk.CTkLabel(scroll, text="No quotas configured.",
                         font=(FONT_FAMILY, FONT_SIZES["md"]),
                         text_color=self._palette.text_muted).pack()
            return

        for qt in quotas:
            self._build_quota_predictions(scroll, qt)

    def _build_quota_predictions(self, parent, qt) -> None:
        """Build prediction section for a single quota."""
        latest = self._app.record_service.get_latest_record(qt.id)
        remaining = latest.remaining if latest else qt.total_capacity
        prediction = self._app.prediction_service.will_quota_last(qt, remaining)
        burn_rate = self._app.prediction_service.get_burn_rate(qt, remaining)

        # Section header
        section = ctk.CTkFrame(
            parent, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        section.pack(fill="x", pady=(0, PADDING["lg"]))

        inner = ctk.CTkFrame(section, fg_color="transparent")
        inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        # Title
        title_frame = ctk.CTkFrame(inner, fg_color="transparent")
        title_frame.pack(fill="x", pady=(0, PADDING["md"]))

        ctk.CTkLabel(
            title_frame, text=f"📦 {qt.name}",
            font=(FONT_FAMILY, FONT_SIZES["xl"], "bold"),
            text_color=self._palette.accent_primary, anchor="w",
        ).pack(side="left")

        # Status badge
        status = prediction["will_last"]
        badge_text = "✅ SAFE" if status else "⚠️ AT RISK"
        badge_color = self._palette.accent_success if status else self._palette.accent_danger

        ctk.CTkLabel(
            title_frame, text=badge_text,
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=badge_color, anchor="e",
        ).pack(side="right")

        # Stats cards row
        cards = ctk.CTkFrame(inner, fg_color="transparent")
        cards.pack(fill="x", pady=(0, PADDING["md"]))
        for i in range(5):
            cards.grid_columnconfigure(i, weight=1)

        StatCard(
            cards, label="Remaining", value=format_gb(remaining),
            icon="📦", theme=self._app.theme,
        ).grid(row=0, column=0, padx=PADDING["xs"], sticky="nsew")

        StatCard(
            cards, label="Avg Daily Usage", value=format_gb(prediction["avg_daily"]),
            icon="📊", accent_color=CHART_COLORS[0], theme=self._app.theme,
        ).grid(row=0, column=1, padx=PADDING["xs"], sticky="nsew")

        StatCard(
            cards, label="Days Until Reset",
            value=f"{prediction['days_until_reset']} days",
            icon="⏳", accent_color=CHART_COLORS[4], theme=self._app.theme,
        ).grid(row=0, column=2, padx=PADDING["xs"], sticky="nsew")

        depletion_val = format_days(prediction["days_until_depletion"])
        StatCard(
            cards, label="Runs Out In", value=depletion_val,
            icon="💀", accent_color=CHART_COLORS[1], theme=self._app.theme,
        ).grid(row=0, column=3, padx=PADDING["xs"], sticky="nsew")

        StatCard(
            cards, label="Burn Rate", value=burn_rate,
            icon="🔥", accent_color=CHART_COLORS[3], theme=self._app.theme,
        ).grid(row=0, column=4, padx=PADDING["xs"], sticky="nsew")

        # Prediction message
        if prediction["days_until_depletion"] is not None:
            msg = (
                f"At current usage rate ({format_gb(prediction['avg_daily'])}/day), "
                f"{qt.name} will run out in approximately "
                f"{format_days(prediction['days_until_depletion'])}."
            )
            if not prediction["will_last"]:
                msg += f" ⚠️ Deficit: {format_gb(prediction['deficit'])}."
        else:
            msg = "Not enough data to predict. Keep recording daily!"

        ctk.CTkLabel(
            inner, text=msg,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
            anchor="w", wraplength=700,
        ).pack(fill="x", pady=(0, PADDING["md"]))

        # Forecast chart (next 7 days)
        forecast = self._app.prediction_service.get_forecast(qt.id, days=14)
        if forecast:
            self._build_forecast_chart(inner, forecast, qt.name)

    def _build_forecast_chart(self, parent, forecast: list[dict], qt_name: str) -> None:
        """Build forecast line chart."""
        dates = [f["date"][-5:] for f in forecast]
        remaining = [f["predicted_remaining"] for f in forecast]
        cumulative = [f["cumulative_usage"] for f in forecast]

        fig = Figure(figsize=(9, 3.5), dpi=100, facecolor=self._palette.chart_bg)
        ax = fig.add_subplot(111)
        ax.set_facecolor(self._palette.chart_bg)
        ax.tick_params(colors=self._palette.text_primary, labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color(self._palette.chart_grid)
        ax.spines["left"].set_color(self._palette.chart_grid)
        ax.grid(True, alpha=0.2, color=self._palette.chart_grid)

        ax.fill_between(range(len(dates)), remaining, alpha=0.15, color=CHART_COLORS[0])
        ax.plot(dates, remaining, color=CHART_COLORS[0], linewidth=2.5,
                marker="o", markersize=4, label="Predicted Remaining")
        ax.axhline(y=0, color=self._palette.accent_danger, linestyle="--",
                   alpha=0.6, label="Empty")

        ax.set_title(f"{qt_name} — 14-Day Forecast", fontsize=13,
                     fontweight="bold", color=self._palette.text_primary)
        ax.set_ylabel("Remaining (GB)", color=self._palette.text_secondary, fontsize=10)
        ax.legend(facecolor=self._palette.bg_card, edgecolor=self._palette.border_primary,
                  labelcolor=self._palette.text_primary, fontsize=9)

        if len(dates) > 10:
            fig.autofmt_xdate(rotation=45)

        fig.tight_layout()

        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="x", pady=PADDING["sm"])
