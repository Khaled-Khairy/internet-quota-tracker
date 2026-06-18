"""
Alert Banner widget — in-app notification bar for warnings.
"""

import customtkinter as ctk
from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS


class AlertBanner(ctk.CTkFrame):
    """An in-app alert banner with icon, message, and dismiss button."""

    def __init__(
        self,
        parent,
        message: str = "",
        level: str = "info",
        dismissable: bool = True,
        theme: str = "dark",
        **kwargs,
    ):
        self._palette = get_palette(theme)
        colors = self._get_level_colors(level)

        super().__init__(
            parent,
            fg_color=colors["bg"],
            corner_radius=RADIUS["md"],
            border_width=1,
            border_color=colors["border"],
            **kwargs,
        )

        inner = ctk.CTkFrame(self, fg_color="transparent")
        inner.pack(fill="x", padx=PADDING["md"], pady=PADDING["sm"])

        # Icon
        icon_label = ctk.CTkLabel(
            inner,
            text=colors["icon"],
            font=(FONT_FAMILY, FONT_SIZES["lg"]),
        )
        icon_label.pack(side="left", padx=(0, PADDING["sm"]))

        # Message
        msg_label = ctk.CTkLabel(
            inner,
            text=message,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=colors["text"],
            anchor="w",
            wraplength=600,
        )
        msg_label.pack(side="left", fill="x", expand=True)

        # Dismiss button
        if dismissable:
            dismiss_btn = ctk.CTkButton(
                inner,
                text="✕",
                width=28,
                height=28,
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                fg_color="transparent",
                hover_color=colors["border"],
                text_color=colors["text"],
                command=self._dismiss,
            )
            dismiss_btn.pack(side="right")

    def _get_level_colors(self, level: str) -> dict[str, str]:
        """Return colors for the given alert level."""
        if level == "danger" or level == "error":
            return {
                "bg": "#2D1215",
                "border": "#F87171",
                "text": "#FCA5A5",
                "icon": "🔴",
            }
        elif level == "warning":
            return {
                "bg": "#2D2415",
                "border": "#FBBF24",
                "text": "#FDE68A",
                "icon": "🟡",
            }
        elif level == "success":
            return {
                "bg": "#152D1A",
                "border": "#34D399",
                "text": "#A7F3D0",
                "icon": "🟢",
            }
        else:  # info
            return {
                "bg": "#15202D",
                "border": "#38BDF8",
                "text": "#BAE6FD",
                "icon": "🔵",
            }

    def _dismiss(self) -> None:
        """Remove this banner."""
        self.pack_forget()
        self.destroy()
