"""
Import page — CSV/Excel data import with preview.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS


class ImportPage(ctk.CTkFrame):
    """Import data from CSV or Excel files."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)
        self._build()

    def _build(self) -> None:
        """Build the import page."""
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=self._palette.bg_tertiary,
        )
        scroll.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        ctk.CTkLabel(
            scroll, text="📥 Import Data",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["sm"]))

        ctk.CTkLabel(
            scroll, text="Import existing data from CSV or Excel files.",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["lg"]))

        # Format guide
        guide_card = ctk.CTkFrame(
            scroll, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        guide_card.pack(fill="x", pady=(0, PADDING["lg"]))

        guide_inner = ctk.CTkFrame(guide_card, fg_color="transparent")
        guide_inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            guide_inner, text="📋 Expected File Format",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["sm"]))

        format_text = (
            "Your file should have columns matching your quota names.\n"
            "The first column should be 'Date' in YYYY-MM-DD format.\n"
            "Values should be REMAINING quota in GB.\n\n"
            "Example:\n"
            "Date,Main,PS\n"
            "2026-06-01,120,35\n"
            "2026-06-02,118,34\n"
            "2026-06-03,115.5,33.2"
        )

        ctk.CTkLabel(
            guide_inner, text=format_text,
            font=("Consolas", FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary, anchor="w",
            justify="left",
        ).pack(fill="x")

        # Current quota names reference
        quotas = self._app.get_active_quotas()
        if quotas:
            names = ", ".join([qt.name.replace(" Quota", "") for qt in quotas])
            ctk.CTkLabel(
                guide_inner,
                text=f"\n💡 Your current quota column names: {names}",
                font=(FONT_FAMILY, FONT_SIZES["sm"], "bold"),
                text_color=self._palette.accent_info, anchor="w",
            ).pack(fill="x")

        # Import buttons
        import_card = ctk.CTkFrame(
            scroll, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        import_card.pack(fill="x", pady=(0, PADDING["lg"]))

        import_inner = ctk.CTkFrame(import_card, fg_color="transparent")
        import_inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            import_inner, text="📂 Select File to Import",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["md"]))

        btn_row = ctk.CTkFrame(import_inner, fg_color="transparent")
        btn_row.pack(fill="x")

        ctk.CTkButton(
            btn_row, text="📄 Import CSV",
            height=44, width=160,
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            fg_color=self._palette.accent_primary,
            hover_color=self._palette.accent_secondary,
            command=self._import_csv,
        ).pack(side="left", padx=(0, PADDING["md"]))

        ctk.CTkButton(
            btn_row, text="📊 Import Excel",
            height=44, width=160,
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            fg_color=self._palette.accent_success,
            hover_color="#26a641",
            command=self._import_excel,
        ).pack(side="left")

        # Results
        self._result_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        self._result_frame.pack(fill="x", pady=PADDING["md"])

    def _import_csv(self) -> None:
        """Import from CSV file."""
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if not file_path:
            return
        self._run_import(file_path, "csv")

    def _import_excel(self) -> None:
        """Import from Excel file."""
        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls"), ("All files", "*.*")],
        )
        if not file_path:
            return
        self._run_import(file_path, "excel")

    def _run_import(self, file_path: str, file_type: str) -> None:
        """Execute the import and show results."""
        profile_id = self._app.get_active_profile_id()

        if file_type == "csv":
            result = self._app.import_service.import_csv(file_path, profile_id)
        else:
            result = self._app.import_service.import_excel(file_path, profile_id)

        # Clear previous results
        for w in self._result_frame.winfo_children():
            w.destroy()

        # Show results
        card = ctk.CTkFrame(
            self._result_frame, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        card.pack(fill="x")

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            inner, text="📊 Import Results",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["sm"]))

        imported = result.get("imported", 0)
        skipped = result.get("skipped", 0)
        errors = result.get("errors", [])

        ctk.CTkLabel(
            inner, text=f"✅ Imported: {imported} records",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.accent_success, anchor="w",
        ).pack(fill="x")

        if skipped > 0:
            ctk.CTkLabel(
                inner, text=f"⚠️ Skipped: {skipped} records",
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                text_color=self._palette.accent_warning, anchor="w",
            ).pack(fill="x")

        if errors:
            ctk.CTkLabel(
                inner, text=f"❌ Errors ({len(errors)}):",
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                text_color=self._palette.accent_danger, anchor="w",
            ).pack(fill="x", pady=(PADDING["sm"], 0))

            for err in errors[:10]:
                ctk.CTkLabel(
                    inner, text=f"  • {err}",
                    font=(FONT_FAMILY, FONT_SIZES["xs"]),
                    text_color=self._palette.accent_danger, anchor="w",
                ).pack(fill="x")
