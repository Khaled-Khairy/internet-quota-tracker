"""
Excel report generator using OpenPyXL.
"""

from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from utils.formatters import format_gb, format_percentage, format_days
from utils.constants import DATE_FORMAT


class ExcelReportGenerator:
    """Generate Excel usage reports with styled worksheets."""

    # Style constants
    HEADER_FILL = PatternFill(start_color="6C63FF", end_color="6C63FF", fill_type="solid")
    HEADER_FONT = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    TITLE_FONT = Font(name="Segoe UI", size=16, bold=True, color="6C63FF")
    SUBTITLE_FONT = Font(name="Segoe UI", size=11, color="6B7280")
    BODY_FONT = Font(name="Segoe UI", size=10, color="1F2937")
    BOLD_FONT = Font(name="Segoe UI", size=10, bold=True, color="1F2937")
    SUCCESS_FONT = Font(name="Segoe UI", size=10, bold=True, color="10B981")
    DANGER_FONT = Font(name="Segoe UI", size=10, bold=True, color="EF4444")
    ALT_FILL = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")
    THIN_BORDER = Border(
        left=Side(style="thin", color="E5E7EB"),
        right=Side(style="thin", color="E5E7EB"),
        top=Side(style="thin", color="E5E7EB"),
        bottom=Side(style="thin", color="E5E7EB"),
    )

    def __init__(self, app) -> None:
        self._app = app

    def generate(
        self,
        file_path: str,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> str:
        """Generate a comprehensive Excel report."""
        wb = Workbook()

        # Remove default sheet
        wb.remove(wb.active)

        # Overview sheet
        self._build_overview_sheet(wb, start_date, end_date)

        # Per-quota data sheets
        quotas = self._app.get_active_quotas()
        for qt in quotas:
            self._build_quota_sheet(wb, qt, start_date, end_date)

        # Analytics sheet
        self._build_analytics_sheet(wb)

        wb.save(file_path)
        return file_path

    def _build_overview_sheet(self, wb: Workbook, start_date, end_date) -> None:
        """Build the overview summary sheet."""
        ws = wb.create_sheet("Overview")

        # Title
        ws.merge_cells("A1:F1")
        ws["A1"] = "Internet Quota Tracker — Report"
        ws["A1"].font = self.TITLE_FONT
        ws["A1"].alignment = Alignment(horizontal="left")

        # Info
        profile = self._app.profile_service.get_by_id(self._app.get_active_profile_id())
        ws["A3"] = f"ISP Profile: {profile.name if profile else '—'}"
        ws["A3"].font = self.SUBTITLE_FONT
        ws["A4"] = f"Generated: {datetime.now().strftime('%d %b %Y %H:%M')}"
        ws["A4"].font = self.SUBTITLE_FONT
        if start_date and end_date:
            ws["A5"] = f"Period: {start_date} to {end_date}"
            ws["A5"].font = self.SUBTITLE_FONT

        # Summary table
        row = 7
        headers = ["Quota", "Capacity", "Remaining", "Used", "Usage %", "Avg Daily", "Days to Depletion", "Status"]
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=h)
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center")
            cell.border = self.THIN_BORDER

        quotas = self._app.get_active_quotas()
        for i, qt in enumerate(quotas):
            row += 1
            latest = self._app.record_service.get_latest_record(qt.id)
            remaining = latest.remaining if latest else qt.total_capacity
            used = qt.total_capacity - remaining
            pct = (used / qt.total_capacity * 100) if qt.total_capacity > 0 else 0
            prediction = self._app.prediction_service.will_quota_last(qt, remaining)

            values = [
                qt.name,
                f"{qt.total_capacity:.1f} GB",
                f"{remaining:.2f} GB",
                f"{used:.2f} GB",
                f"{pct:.1f}%",
                f"{prediction['avg_daily']:.2f} GB",
                format_days(prediction["days_until_depletion"]),
                "✅ Safe" if prediction["will_last"] else "⚠️ At Risk",
            ]

            for col, val in enumerate(values, 1):
                cell = ws.cell(row=row, column=col, value=val)
                cell.font = self.BODY_FONT
                cell.border = self.THIN_BORDER
                cell.alignment = Alignment(horizontal="center")

                if col == 8:
                    cell.font = self.SUCCESS_FONT if prediction["will_last"] else self.DANGER_FONT

                if i % 2 == 1:
                    cell.fill = self.ALT_FILL

        # Auto-width
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18

    def _build_quota_sheet(self, wb: Workbook, qt, start_date, end_date) -> None:
        """Build a data sheet for a specific quota type."""
        sheet_name = qt.name[:31]  # Excel 31-char limit
        ws = wb.create_sheet(sheet_name)

        # Title
        ws.merge_cells("A1:E1")
        ws["A1"] = f"{qt.name} — Daily Records"
        ws["A1"].font = self.TITLE_FONT

        # Headers
        headers = ["Date", "Remaining (GB)", "Daily Usage (GB)", "Cumulative Usage (GB)", "Notes"]
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col, value=h)
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.border = self.THIN_BORDER
            cell.alignment = Alignment(horizontal="center")

        # Data
        records = self._app.record_service.get_records_by_quota(
            qt.id, start_date=start_date, end_date=end_date
        )

        cumulative = 0.0
        for i, rec in enumerate(records):
            row = i + 4
            if rec.daily_usage:
                cumulative += rec.daily_usage

            values = [
                rec.record_date,
                rec.remaining,
                rec.daily_usage if rec.daily_usage is not None else "",
                round(cumulative, 2),
                rec.notes or "",
            ]

            for col, val in enumerate(values, 1):
                cell = ws.cell(row=row, column=col, value=val)
                cell.font = self.BODY_FONT
                cell.border = self.THIN_BORDER

                if isinstance(val, float):
                    cell.number_format = "#,##0.00"
                    cell.alignment = Alignment(horizontal="right")

                if i % 2 == 1:
                    cell.fill = self.ALT_FILL

        # Column widths
        widths = [14, 16, 18, 20, 30]
        for col, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = w

    def _build_analytics_sheet(self, wb: Workbook) -> None:
        """Build analytics summary sheet."""
        ws = wb.create_sheet("Analytics")

        ws["A1"] = "Analytics Summary"
        ws["A1"].font = self.TITLE_FONT

        quotas = self._app.get_active_quotas()
        row = 3

        for qt in quotas:
            ws.cell(row=row, column=1, value=qt.name).font = Font(
                name="Segoe UI", size=13, bold=True, color="6C63FF"
            )
            row += 1

            stats = self._app.analytics_service.get_overall_stats(qt.id)
            highest = self._app.analytics_service.get_highest_usage_day(qt.id)
            lowest = self._app.analytics_service.get_lowest_usage_day(qt.id)
            comparison = self._app.analytics_service.get_monthly_comparison(qt.id)

            analytics_data = [
                ("Total Records", str(stats["total_records"])),
                ("Total Usage", format_gb(stats["total_usage"])),
                ("Average Daily", format_gb(stats["avg_daily"])),
                ("Maximum Daily", format_gb(stats["max_daily"])),
                ("Minimum Daily", format_gb(stats["min_daily"])),
                ("Highest Usage Day", f"{highest['date']} ({format_gb(highest['usage'])})" if highest else "—"),
                ("Lowest Usage Day", f"{lowest['date']} ({format_gb(lowest['usage'])})" if lowest else "—"),
                ("Current Month Usage", format_gb(comparison["current_month"])),
                ("Previous Month Usage", format_gb(comparison["previous_month"])),
                ("Month-over-Month Change", f"{comparison['change_pct']:+.1f}%"),
            ]

            for label, value in analytics_data:
                ws.cell(row=row, column=1, value=label).font = self.BOLD_FONT
                ws.cell(row=row, column=2, value=value).font = self.BODY_FONT
                ws.cell(row=row, column=1).border = self.THIN_BORDER
                ws.cell(row=row, column=2).border = self.THIN_BORDER
                row += 1

            # Weekday analysis
            row += 1
            ws.cell(row=row, column=1, value="Weekday Analysis").font = self.BOLD_FONT
            row += 1

            weekday_data = self._app.analytics_service.get_weekday_analysis(qt.id)
            for wd in weekday_data:
                ws.cell(row=row, column=1, value=wd["weekday"]).font = self.BODY_FONT
                ws.cell(row=row, column=2, value=f"{wd['avg_usage']:.2f} GB").font = self.BODY_FONT
                ws.cell(row=row, column=1).border = self.THIN_BORDER
                ws.cell(row=row, column=2).border = self.THIN_BORDER
                row += 1

            row += 2

        # Column widths
        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 30
