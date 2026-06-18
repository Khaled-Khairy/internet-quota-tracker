"""
Progress Ring widget — circular/linear progress indicator for quota usage.
"""

import customtkinter as ctk
import math
from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS


class ProgressRing(ctk.CTkFrame):
    """A circular progress indicator drawn on a canvas."""

    def __init__(
        self,
        parent,
        label: str = "",
        percentage: float = 0.0,
        size: int = 120,
        thickness: int = 10,
        theme: str = "dark",
        **kwargs,
    ):
        self._palette = get_palette(theme)
        super().__init__(parent, fg_color="transparent", **kwargs)

        self._size = size
        self._thickness = thickness
        self._percentage = min(max(percentage, 0), 100)

        # Canvas for the ring
        self._canvas = ctk.CTkCanvas(
            self,
            width=size,
            height=size,
            bg=self._palette.bg_primary,
            highlightthickness=0,
        )
        self._canvas.pack(pady=(0, PADDING["sm"]))

        # Label below ring
        self._label = ctk.CTkLabel(
            self,
            text=label,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
        )
        self._label.pack()

        self._draw()

    def _get_color(self) -> str:
        """Return color based on percentage used."""
        if self._percentage >= 95:
            return self._palette.accent_danger
        elif self._percentage >= 90:
            return "#FF5722"
        elif self._percentage >= 75:
            return self._palette.accent_warning
        elif self._percentage >= 50:
            return self._palette.accent_info
        else:
            return self._palette.accent_success

    def _draw(self) -> None:
        """Draw the progress ring."""
        self._canvas.delete("all")

        cx = self._size // 2
        cy = self._size // 2
        r = (self._size - self._thickness) // 2
        pad = self._thickness // 2

        # Background arc
        self._canvas.create_oval(
            pad, pad, self._size - pad, self._size - pad,
            outline=self._palette.progress_bg,
            width=self._thickness,
        )

        # Progress arc
        if self._percentage > 0:
            extent = -(self._percentage / 100) * 360
            color = self._get_color()
            self._canvas.create_arc(
                pad, pad, self._size - pad, self._size - pad,
                start=90,
                extent=extent,
                outline=color,
                width=self._thickness,
                style="arc",
            )

        # Center text
        self._canvas.create_text(
            cx, cy,
            text=f"{self._percentage:.0f}%",
            fill=self._palette.text_primary,
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
        )

    def update_progress(self, percentage: float, label: str | None = None) -> None:
        """Update the progress value."""
        self._percentage = min(max(percentage, 0), 100)
        self._draw()
        if label is not None:
            self._label.configure(text=label)


class ProgressBar(ctk.CTkFrame):
    """A horizontal progress bar with label and percentage."""

    def __init__(
        self,
        parent,
        label: str = "",
        percentage: float = 0.0,
        theme: str = "dark",
        height: int = 24,
        show_label: bool = True,
        **kwargs,
    ):
        self._palette = get_palette(theme)
        super().__init__(parent, fg_color="transparent", **kwargs)

        self._percentage = min(max(percentage, 0), 100)

        if show_label:
            # Label row
            label_row = ctk.CTkFrame(self, fg_color="transparent")
            label_row.pack(fill="x", pady=(0, PADDING["xs"]))

            self._label = ctk.CTkLabel(
                label_row,
                text=label,
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                text_color=self._palette.text_secondary,
                anchor="w",
            )
            self._label.pack(side="left")

            self._pct_label = ctk.CTkLabel(
                label_row,
                text=f"{self._percentage:.1f}%",
                font=(FONT_FAMILY, FONT_SIZES["sm"], "bold"),
                text_color=self._palette.text_primary,
                anchor="e",
            )
            self._pct_label.pack(side="right")

        # Progress bar
        color = self._get_color()
        self._bar = ctk.CTkProgressBar(
            self,
            height=height,
            corner_radius=RADIUS["sm"],
            fg_color=self._palette.progress_bg,
            progress_color=color,
        )
        self._bar.set(self._percentage / 100)
        self._bar.pack(fill="x")

    def _get_color(self) -> str:
        """Return color based on percentage used."""
        if self._percentage >= 95:
            return self._palette.accent_danger
        elif self._percentage >= 90:
            return "#FF5722"
        elif self._percentage >= 75:
            return self._palette.accent_warning
        elif self._percentage >= 50:
            return self._palette.accent_info
        else:
            return self._palette.accent_success

    def update_progress(self, percentage: float, label: str | None = None) -> None:
        """Update progress."""
        self._percentage = min(max(percentage, 0), 100)
        color = self._get_color()
        self._bar.configure(progress_color=color)
        self._bar.set(self._percentage / 100)
        if hasattr(self, "_pct_label"):
            self._pct_label.configure(text=f"{self._percentage:.1f}%")
        if label and hasattr(self, "_label"):
            self._label.configure(text=label)
