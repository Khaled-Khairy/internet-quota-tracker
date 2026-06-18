"""
Theme system — color palettes, fonts, and style constants for dark/light modes.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ColorPalette:
    """A complete color palette for the application."""

    # Backgrounds
    bg_primary: str
    bg_secondary: str
    bg_tertiary: str
    bg_card: str
    bg_hover: str
    bg_input: str

    # Text
    text_primary: str
    text_secondary: str
    text_muted: str
    text_inverse: str

    # Accent colors
    accent_primary: str
    accent_secondary: str
    accent_success: str
    accent_warning: str
    accent_danger: str
    accent_info: str

    # Borders
    border_primary: str
    border_secondary: str

    # Sidebar
    sidebar_bg: str
    sidebar_hover: str
    sidebar_active: str
    sidebar_text: str

    # Progress bar
    progress_bg: str
    progress_fill: str

    # Chart
    chart_bg: str
    chart_grid: str


DARK_PALETTE = ColorPalette(
    # Backgrounds
    bg_primary="#0F1117",
    bg_secondary="#161B22",
    bg_tertiary="#1C2333",
    bg_card="#1C2333",
    bg_hover="#252D3D",
    bg_input="#0D1117",

    # Text
    text_primary="#E6EDF3",
    text_secondary="#9CA3AF",
    text_muted="#6B7280",
    text_inverse="#0F1117",

    # Accents
    accent_primary="#6C63FF",
    accent_secondary="#A78BFA",
    accent_success="#34D399",
    accent_warning="#FBBF24",
    accent_danger="#F87171",
    accent_info="#38BDF8",

    # Borders
    border_primary="#30363D",
    border_secondary="#21262D",

    # Sidebar
    sidebar_bg="#0D1117",
    sidebar_hover="#161B22",
    sidebar_active="#6C63FF",
    sidebar_text="#9CA3AF",

    # Progress
    progress_bg="#21262D",
    progress_fill="#6C63FF",

    # Chart
    chart_bg="#161B22",
    chart_grid="#30363D",
)


LIGHT_PALETTE = ColorPalette(
    # Backgrounds
    bg_primary="#FAFBFC",
    bg_secondary="#FFFFFF",
    bg_tertiary="#F3F4F6",
    bg_card="#FFFFFF",
    bg_hover="#F0F1F3",
    bg_input="#FFFFFF",

    # Text
    text_primary="#1F2937",
    text_secondary="#4B5563",
    text_muted="#9CA3AF",
    text_inverse="#FFFFFF",

    # Accents
    accent_primary="#6C63FF",
    accent_secondary="#8B5CF6",
    accent_success="#10B981",
    accent_warning="#F59E0B",
    accent_danger="#EF4444",
    accent_info="#3B82F6",

    # Borders
    border_primary="#E5E7EB",
    border_secondary="#D1D5DB",

    # Sidebar
    sidebar_bg="#FFFFFF",
    sidebar_hover="#F3F4F6",
    sidebar_active="#6C63FF",
    sidebar_text="#4B5563",

    # Progress
    progress_bg="#E5E7EB",
    progress_fill="#6C63FF",

    # Chart
    chart_bg="#FFFFFF",
    chart_grid="#E5E7EB",
)


# Fonts
FONT_FAMILY: str = "Segoe UI"
FONT_SIZES: dict[str, int] = {
    "xs": 10,
    "sm": 12,
    "md": 14,
    "lg": 16,
    "xl": 20,
    "2xl": 24,
    "3xl": 32,
    "4xl": 40,
}

# Spacing
PADDING: dict[str, int] = {
    "xs": 4,
    "sm": 8,
    "md": 12,
    "lg": 16,
    "xl": 20,
    "2xl": 24,
    "3xl": 32,
}

# Border radius
RADIUS: dict[str, int] = {
    "sm": 4,
    "md": 8,
    "lg": 12,
    "xl": 16,
    "full": 9999,
}


def get_palette(theme: str = "dark") -> ColorPalette:
    """Return the color palette for the given theme."""
    if theme == "light":
        return LIGHT_PALETTE
    return DARK_PALETTE
