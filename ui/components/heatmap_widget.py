"""
Heatmap Widget — GitHub-style contribution/consumption heatmap.
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING


class HeatmapWidget(ctk.CTkFrame):
    """A GitHub-style contribution heatmap showing daily usage intensity."""

    # Intensity levels (5 shades)
    DARK_LEVELS = [
        "#161B22",  # Level 0 — no data / zero
        "#0E4429",  # Level 1 — low
        "#006D32",  # Level 2 — medium-low
        "#26A641",  # Level 3 — medium-high
        "#39D353",  # Level 4 — high
    ]
    LIGHT_LEVELS = [
        "#EBEDF0",
        "#9BE9A8",
        "#40C463",
        "#30A14E",
        "#216E39",
    ]

    def __init__(
        self,
        parent,
        data: dict[str, float] | None = None,
        days: int = 365,
        cell_size: int = 12,
        cell_gap: int = 2,
        theme: str = "dark",
        **kwargs,
    ):
        self._palette = get_palette(theme)
        super().__init__(parent, fg_color=self._palette.bg_card, corner_radius=8, **kwargs)

        self._data = data or {}
        self._days = days
        self._cell_size = cell_size
        self._cell_gap = cell_gap
        self._theme = theme
        self._levels = self.DARK_LEVELS if theme == "dark" else self.LIGHT_LEVELS

        self._tooltip_label = None
        self._build()

    def _build(self) -> None:
        """Build the heatmap grid."""
        # Title
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=PADDING["lg"], pady=(PADDING["md"], PADDING["xs"]))

        ctk.CTkLabel(
            title_frame,
            text="📊 Consumption Heatmap",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(side="left")

        # Compute grid dimensions
        today = datetime.now()
        start = today - timedelta(days=self._days)
        total = self._cell_size + self._cell_gap
        weeks = (self._days // 7) + 2
        canvas_w = weeks * total + 40
        canvas_h = 7 * total + 30

        # Canvas
        self._canvas = ctk.CTkCanvas(
            self,
            width=min(canvas_w, 900),
            height=canvas_h,
            bg=self._palette.bg_card,
            highlightthickness=0,
        )
        self._canvas.pack(padx=PADDING["lg"], pady=(0, PADDING["sm"]))

        # Scrollbar for wide heatmaps
        if canvas_w > 900:
            h_scroll = ctk.CTkScrollbar(self, orientation="horizontal", command=self._canvas.xview)
            self._canvas.configure(xscrollcommand=h_scroll.set, scrollregion=(0, 0, canvas_w, canvas_h))
            h_scroll.pack(fill="x", padx=PADDING["lg"])

        # Day labels
        day_labels = ["", "Mon", "", "Wed", "", "Fri", ""]
        for i, label in enumerate(day_labels):
            if label:
                y = i * total + 20
                self._canvas.create_text(
                    15, y + self._cell_size // 2,
                    text=label,
                    fill=self._palette.text_muted,
                    font=(FONT_FAMILY, 8),
                    anchor="e",
                )

        # Draw cells
        max_val = max(self._data.values()) if self._data else 1
        if max_val <= 0:
            max_val = 1

        current = start
        x_offset = 25

        while current <= today:
            # Start a new column at each Sunday
            if current.weekday() == 6 or current == start:
                col_x = x_offset
                x_offset += total

            day_of_week = current.weekday()
            # Adjust: Mon=0..Sun=6 -> display Sun=0, Mon=1...Sat=6
            row = (day_of_week + 1) % 7

            y = row * total + 15
            x = col_x

            date_str = current.strftime("%Y-%m-%d")
            value = self._data.get(date_str, 0)
            level = self._get_level(value, max_val)
            color = self._levels[level]

            rect = self._canvas.create_rectangle(
                x, y, x + self._cell_size, y + self._cell_size,
                fill=color, outline="", width=0,
            )

            # Tooltip on hover
            self._canvas.tag_bind(rect, "<Enter>",
                lambda e, d=date_str, v=value: self._show_tooltip(e, d, v))
            self._canvas.tag_bind(rect, "<Leave>", self._hide_tooltip)

            current += timedelta(days=1)

        # Legend
        legend_frame = ctk.CTkFrame(self, fg_color="transparent")
        legend_frame.pack(fill="x", padx=PADDING["lg"], pady=(0, PADDING["md"]))

        ctk.CTkLabel(
            legend_frame,
            text="Less",
            font=(FONT_FAMILY, 9),
            text_color=self._palette.text_muted,
        ).pack(side="left", padx=(0, 4))

        for color in self._levels:
            box = ctk.CTkFrame(legend_frame, fg_color=color, width=12, height=12, corner_radius=2)
            box.pack(side="left", padx=1)
            box.pack_propagate(False)

        ctk.CTkLabel(
            legend_frame,
            text="More",
            font=(FONT_FAMILY, 9),
            text_color=self._palette.text_muted,
        ).pack(side="left", padx=(4, 0))

    def _get_level(self, value: float, max_val: float) -> int:
        """Map a value to an intensity level 0-4."""
        if value <= 0:
            return 0
        ratio = value / max_val
        if ratio < 0.25:
            return 1
        elif ratio < 0.5:
            return 2
        elif ratio < 0.75:
            return 3
        else:
            return 4

    def _show_tooltip(self, event, date_str: str, value: float) -> None:
        """Show tooltip on hover."""
        if self._tooltip_label:
            self._tooltip_label.destroy()
        self._tooltip_label = ctk.CTkLabel(
            self._canvas,
            text=f"{date_str}: {value:.2f} GB",
            font=(FONT_FAMILY, 10),
            fg_color=self._palette.bg_tertiary,
            text_color=self._palette.text_primary,
            corner_radius=4,
        )
        self._tooltip_label.place(x=event.x + 10, y=event.y - 20)

    def _hide_tooltip(self, event=None) -> None:
        """Hide tooltip."""
        if self._tooltip_label:
            self._tooltip_label.destroy()
            self._tooltip_label = None

    def update_data(self, data: dict[str, float]) -> None:
        """Update heatmap with new data."""
        self._data = data
        for widget in self.winfo_children():
            widget.destroy()
        self._build()
