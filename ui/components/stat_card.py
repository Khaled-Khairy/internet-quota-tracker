"""
Stat Card widget — displays a metric with label, value, and optional icon/trend.
"""

import customtkinter as ctk
from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS


class StatCard(ctk.CTkFrame):
    """A card widget showing a stat label, value, and optional subtitle."""

    def __init__(
        self,
        parent,
        label: str = "",
        value: str = "—",
        subtitle: str = "",
        icon: str = "",
        accent_color: str | None = None,
        theme: str = "dark",
        **kwargs,
    ):
        self._palette = get_palette(theme)
        self._accent = accent_color or self._palette.accent_primary

        super().__init__(
            parent,
            fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1,
            border_color=self._palette.border_primary,
            **kwargs,
        )

        self.configure(cursor="hand2")

        # Inner padding frame
        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=PADDING["lg"], pady=PADDING["lg"])

        # Top row: icon + label
        top_row = ctk.CTkFrame(inner, fg_color="transparent")
        top_row.pack(fill="x", anchor="w")

        if icon:
            icon_label = ctk.CTkLabel(
                top_row,
                text=icon,
                font=(FONT_FAMILY, FONT_SIZES["xl"]),
                text_color=self._accent,
            )
            icon_label.pack(side="left", padx=(0, PADDING["sm"]))

        self._label = ctk.CTkLabel(
            top_row,
            text=label.upper(),
            font=(FONT_FAMILY, FONT_SIZES["xs"], "bold"),
            text_color=self._palette.text_muted,
            anchor="w",
        )
        self._label.pack(side="left", fill="x", expand=True)

        # Value
        self._value_label = ctk.CTkLabel(
            inner,
            text=value,
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        )
        self._value_label.pack(fill="x", pady=(PADDING["sm"], 0))

        # Subtitle / trend
        if subtitle:
            self._subtitle_label = ctk.CTkLabel(
                inner,
                text=subtitle,
                font=(FONT_FAMILY, FONT_SIZES["xs"]),
                text_color=self._palette.text_secondary,
                anchor="w",
            )
            self._subtitle_label.pack(fill="x", pady=(PADDING["xs"], 0))
        else:
            self._subtitle_label = None

        # Accent bar at top
        accent_bar = ctk.CTkFrame(
            self,
            fg_color=self._accent,
            height=3,
            corner_radius=0,
        )
        accent_bar.place(relx=0, rely=0, relwidth=1, anchor="nw")

    def update_value(self, value: str, subtitle: str | None = None) -> None:
        """Update the displayed value and optional subtitle."""
        self._value_label.configure(text=value)
        if subtitle is not None and self._subtitle_label:
            self._subtitle_label.configure(text=subtitle)

    def update_accent(self, color: str) -> None:
        """Update the accent color."""
        self._accent = color
