"""
Reports page — generate PDF, Excel, and CSV reports.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from datetime import datetime, timedelta

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from utils.constants import DATE_FORMAT


class ReportsPage(ctk.CTkFrame):
    """Report generation UI for PDF, Excel, and CSV exports."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)
        self._build()

    def _build(self) -> None:
        """Build the reports page."""
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=self._palette.bg_tertiary,
        )
        scroll.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        ctk.CTkLabel(
            scroll, text="📄 Reports",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["sm"]))

        ctk.CTkLabel(
            scroll, text="Generate and export usage reports in various formats.",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["lg"]))

        # Report type cards
        reports = [
            {
                "title": "📊 Daily Report",
                "desc": "Detailed usage for a specific day across all quotas.",
                "icon": "📅",
                "type": "daily",
            },
            {
                "title": "📆 Weekly Report",
                "desc": "Usage summary for the past 7 days with trends.",
                "icon": "📆",
                "type": "weekly",
            },
            {
                "title": "🗓️ Monthly Report",
                "desc": "Complete monthly analysis with charts and predictions.",
                "icon": "🗓️",
                "type": "monthly",
            },
            {
                "title": "📋 Custom Range Report",
                "desc": "Generate a report for any custom date range.",
                "icon": "📋",
                "type": "custom",
            },
        ]

        for rpt in reports:
            self._build_report_card(scroll, rpt)

        # Export section
        export_card = ctk.CTkFrame(
            scroll, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        export_card.pack(fill="x", pady=PADDING["md"])

        export_inner = ctk.CTkFrame(export_card, fg_color="transparent")
        export_inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            export_inner, text="💾 Quick Export",
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["md"]))

        btn_row = ctk.CTkFrame(export_inner, fg_color="transparent")
        btn_row.pack(fill="x")

        ctk.CTkButton(
            btn_row, text="📥 Export All Data (CSV)",
            height=40, font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_success,
            hover_color="#26a641",
            command=self._export_csv,
        ).pack(side="left", padx=(0, PADDING["md"]))

        ctk.CTkButton(
            btn_row, text="📥 Export All Data (Excel)",
            height=40, font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_info,
            hover_color="#2563eb",
            command=self._export_excel,
        ).pack(side="left")

        # Status
        self._status = ctk.CTkLabel(
            scroll, text="",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.accent_success,
        )
        self._status.pack(fill="x", pady=PADDING["sm"])

    def _build_report_card(self, parent, rpt: dict) -> None:
        """Build a report type card."""
        card = ctk.CTkFrame(
            parent, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        card.pack(fill="x", pady=(0, PADDING["sm"]))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        # Title row
        title_row = ctk.CTkFrame(inner, fg_color="transparent")
        title_row.pack(fill="x", pady=(0, PADDING["sm"]))

        ctk.CTkLabel(
            title_row, text=rpt["title"],
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(side="left")

        ctk.CTkLabel(
            title_row, text=rpt["desc"],
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary, anchor="e",
        ).pack(side="right")

        # Date inputs and buttons
        controls = ctk.CTkFrame(inner, fg_color="transparent")
        controls.pack(fill="x")

        today = datetime.now()
        if rpt["type"] == "daily":
            default_start = today.strftime(DATE_FORMAT)
            default_end = today.strftime(DATE_FORMAT)
        elif rpt["type"] == "weekly":
            default_start = (today - timedelta(days=7)).strftime(DATE_FORMAT)
            default_end = today.strftime(DATE_FORMAT)
        elif rpt["type"] == "monthly":
            default_start = today.replace(day=1).strftime(DATE_FORMAT)
            default_end = today.strftime(DATE_FORMAT)
        else:
            default_start = (today - timedelta(days=30)).strftime(DATE_FORMAT)
            default_end = today.strftime(DATE_FORMAT)

        ctk.CTkLabel(controls, text="From:",
                     font=(FONT_FAMILY, FONT_SIZES["sm"]),
                     text_color=self._palette.text_muted).pack(side="left", padx=(0, 4))

        start_entry = ctk.CTkEntry(
            controls, width=110, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
        )
        start_entry.insert(0, default_start)
        start_entry.pack(side="left", padx=(0, PADDING["sm"]))

        ctk.CTkLabel(controls, text="To:",
                     font=(FONT_FAMILY, FONT_SIZES["sm"]),
                     text_color=self._palette.text_muted).pack(side="left", padx=(0, 4))

        end_entry = ctk.CTkEntry(
            controls, width=110, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
        )
        end_entry.insert(0, default_end)
        end_entry.pack(side="left", padx=(0, PADDING["lg"]))

        ctk.CTkButton(
            controls, text="📄 PDF",
            width=70, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_danger,
            hover_color="#FF1744",
            command=lambda: self._generate_pdf(start_entry.get(), end_entry.get()),
        ).pack(side="left", padx=(0, PADDING["xs"]))

        ctk.CTkButton(
            controls, text="📊 Excel",
            width=70, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_success,
            hover_color="#26a641",
            command=lambda: self._generate_excel(start_entry.get(), end_entry.get()),
        ).pack(side="left")

    def _generate_pdf(self, start_date: str, end_date: str) -> None:
        """Generate a PDF report."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"quota_report_{start_date}_to_{end_date}.pdf",
        )
        if not file_path:
            return

        try:
            from reports.pdf_report import PDFReportGenerator
            generator = PDFReportGenerator(self._app)
            generator.generate(file_path, start_date, end_date)
            self._status.configure(
                text=f"✅ PDF report saved to: {file_path}",
                text_color=self._palette.accent_success,
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {e}")

    def _generate_excel(self, start_date: str, end_date: str) -> None:
        """Generate an Excel report."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"quota_report_{start_date}_to_{end_date}.xlsx",
        )
        if not file_path:
            return

        try:
            from reports.excel_report import ExcelReportGenerator
            generator = ExcelReportGenerator(self._app)
            generator.generate(file_path, start_date, end_date)
            self._status.configure(
                text=f"✅ Excel report saved to: {file_path}",
                text_color=self._palette.accent_success,
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate Excel: {e}")

    def _export_csv(self) -> None:
        """Export all data as CSV."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=f"quota_data_export_{datetime.now().strftime('%Y%m%d')}.csv",
        )
        if not file_path:
            return

        result = self._app.export_service.export_csv(
            file_path, self._app.get_active_profile_id()
        )
        self._status.configure(
            text=f"✅ Exported {result['rows']} rows to: {file_path}",
            text_color=self._palette.accent_success,
        )

    def _export_excel(self) -> None:
        """Export all data as Excel."""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"quota_data_export_{datetime.now().strftime('%Y%m%d')}.xlsx",
        )
        if not file_path:
            return

        try:
            from reports.excel_report import ExcelReportGenerator
            generator = ExcelReportGenerator(self._app)
            generator.generate(file_path)
            self._status.configure(
                text=f"✅ Excel report saved to: {file_path}",
                text_color=self._palette.accent_success,
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export: {e}")
