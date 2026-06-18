"""
Date Range Picker widget.
"""

import customtkinter as ctk
from datetime import datetime, timedelta
from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from utils.constants import DATE_FORMAT


class DateRangePicker(ctk.CTkFrame):
    """A date range picker with preset ranges and custom date entry."""

    def __init__(
        self,
        parent,
        on_change=None,
        theme: str = "dark",
        **kwargs,
    ):
        self._palette = get_palette(theme)
        super().__init__(parent, fg_color="transparent", **kwargs)

        self._on_change = on_change
        today = datetime.now()
        self._start_date = (today - timedelta(days=30)).strftime(DATE_FORMAT)
        self._end_date = today.strftime(DATE_FORMAT)

        # Presets row
        presets_frame = ctk.CTkFrame(self, fg_color="transparent")
        presets_frame.pack(fill="x", pady=(0, PADDING["sm"]))

        presets = [
            ("7D", 7),
            ("14D", 14),
            ("30D", 30),
            ("60D", 60),
            ("90D", 90),
            ("All", 9999),
        ]

        for label, days in presets:
            btn = ctk.CTkButton(
                presets_frame,
                text=label,
                width=45,
                height=28,
                font=(FONT_FAMILY, FONT_SIZES["xs"]),
                fg_color=self._palette.bg_tertiary,
                hover_color=self._palette.accent_primary,
                text_color=self._palette.text_secondary,
                corner_radius=RADIUS["sm"],
                command=lambda d=days: self._set_preset(d),
            )
            btn.pack(side="left", padx=(0, PADDING["xs"]))

        # Custom date inputs
        custom_frame = ctk.CTkFrame(self, fg_color="transparent")
        custom_frame.pack(fill="x")

        ctk.CTkLabel(
            custom_frame,
            text="From:",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
        ).pack(side="left", padx=(0, PADDING["xs"]))

        self._start_entry = ctk.CTkEntry(
            custom_frame,
            width=110,
            height=30,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="YYYY-MM-DD",
        )
        self._start_entry.pack(side="left", padx=(0, PADDING["sm"]))
        self._start_entry.insert(0, self._start_date)

        ctk.CTkLabel(
            custom_frame,
            text="To:",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
        ).pack(side="left", padx=(0, PADDING["xs"]))

        self._end_entry = ctk.CTkEntry(
            custom_frame,
            width=110,
            height=30,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="YYYY-MM-DD",
        )
        self._end_entry.pack(side="left", padx=(0, PADDING["sm"]))
        self._end_entry.insert(0, self._end_date)

        apply_btn = ctk.CTkButton(
            custom_frame,
            text="Apply",
            width=60,
            height=30,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_primary,
            hover_color=self._palette.accent_secondary,
            command=self._apply_custom,
        )
        apply_btn.pack(side="left")

    def _set_preset(self, days: int) -> None:
        """Set a preset date range."""
        today = datetime.now()
        if days >= 9999:
            self._start_date = "2000-01-01"
        else:
            self._start_date = (today - timedelta(days=days)).strftime(DATE_FORMAT)
        self._end_date = today.strftime(DATE_FORMAT)

        self._start_entry.delete(0, "end")
        self._start_entry.insert(0, self._start_date)
        self._end_entry.delete(0, "end")
        self._end_entry.insert(0, self._end_date)

        if self._on_change:
            self._on_change(self._start_date, self._end_date)

    def _apply_custom(self) -> None:
        """Apply custom date range from entries."""
        start = self._start_entry.get().strip()
        end = self._end_entry.get().strip()

        try:
            datetime.strptime(start, DATE_FORMAT)
            datetime.strptime(end, DATE_FORMAT)
        except ValueError:
            return

        self._start_date = start
        self._end_date = end

        if self._on_change:
            self._on_change(self._start_date, self._end_date)

    def get_range(self) -> tuple[str, str]:
        """Return the current date range."""
        return self._start_date, self._end_date
