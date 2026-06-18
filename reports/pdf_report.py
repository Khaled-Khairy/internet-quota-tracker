"""
PDF report generator using ReportLab.
"""

import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
)

from utils.formatters import format_gb, format_percentage, format_days
from utils.constants import DATE_FORMAT


class PDFReportGenerator:
    """Generate PDF usage reports."""

    def __init__(self, app) -> None:
        self._app = app

    def generate(
        self,
        file_path: str,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> str:
        """
        Generate a comprehensive PDF report.
        Returns the file path.
        """
        doc = SimpleDocTemplate(
            file_path,
            pagesize=A4,
            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=2 * cm,
            bottomMargin=2 * cm,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Title"],
            fontSize=22,
            textColor=colors.HexColor("#6C63FF"),
            spaceAfter=20,
        )
        heading_style = ParagraphStyle(
            "CustomHeading",
            parent=styles["Heading2"],
            fontSize=14,
            textColor=colors.HexColor("#1F2937"),
            spaceBefore=16,
            spaceAfter=8,
        )
        body_style = styles["BodyText"]
        body_style.fontSize = 10
        body_style.leading = 14

        elements: list = []

        # Title
        elements.append(Paragraph("Internet Quota Tracker — Usage Report", title_style))

        # Report info
        profile = self._app.profile_service.get_by_id(self._app.get_active_profile_id())
        profile_name = profile.name if profile else "—"
        now = datetime.now().strftime("%d %b %Y %H:%M")
        date_range = ""
        if start_date and end_date:
            date_range = f"Period: {start_date} to {end_date}"
        elif start_date:
            date_range = f"From: {start_date}"

        info_text = f"ISP Profile: {profile_name}<br/>Generated: {now}"
        if date_range:
            info_text += f"<br/>{date_range}"
        elements.append(Paragraph(info_text, body_style))
        elements.append(Spacer(1, 20))

        # Per-quota sections
        quotas = self._app.get_active_quotas()
        for qt in quotas:
            elements.append(Paragraph(f"📦 {qt.name}", heading_style))

            # Current status
            latest = self._app.record_service.get_latest_record(qt.id)
            remaining = latest.remaining if latest else qt.total_capacity
            used = qt.total_capacity - remaining
            pct = (used / qt.total_capacity * 100) if qt.total_capacity > 0 else 0

            status_data = [
                ["Metric", "Value"],
                ["Total Capacity", format_gb(qt.total_capacity)],
                ["Remaining", format_gb(remaining)],
                ["Used", format_gb(used)],
                ["Usage %", format_percentage(pct)],
                ["Reset Day", str(qt.reset_day)],
            ]

            # Prediction
            prediction = self._app.prediction_service.will_quota_last(qt, remaining)
            status_data.append(["Avg Daily Usage", format_gb(prediction["avg_daily"])])
            status_data.append(["Days Until Reset", str(prediction["days_until_reset"])])

            depletion = format_days(prediction["days_until_depletion"])
            status_data.append(["Estimated Depletion", depletion])
            status_data.append([
                "Will Last?",
                "✅ Yes" if prediction["will_last"] else "⚠️ No"
            ])

            table = Table(status_data, colWidths=[3 * inch, 3 * inch])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#6C63FF")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                    colors.white, colors.HexColor("#F9FAFB"),
                ]),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ]))
            elements.append(table)
            elements.append(Spacer(1, 12))

            # Daily records table
            records = self._app.record_service.get_records_by_quota(
                qt.id, start_date=start_date, end_date=end_date
            )
            if records:
                elements.append(Paragraph("Daily Records", heading_style))

                rec_data = [["Date", "Remaining (GB)", "Daily Usage (GB)", "Notes"]]
                for rec in records:
                    rec_data.append([
                        rec.record_date,
                        f"{rec.remaining:.2f}",
                        f"{rec.daily_usage:.2f}" if rec.daily_usage is not None else "—",
                        rec.notes or "",
                    ])

                rec_table = Table(
                    rec_data,
                    colWidths=[1.5 * inch, 1.5 * inch, 1.5 * inch, 2 * inch],
                )
                rec_table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1C2333")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("ALIGN", (1, 0), (2, -1), "RIGHT"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                        colors.white, colors.HexColor("#F9FAFB"),
                    ]),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ]))
                elements.append(rec_table)

            # Analytics summary
            stats = self._app.analytics_service.get_overall_stats(qt.id)
            elements.append(Spacer(1, 8))
            analytics_text = (
                f"<b>Analytics Summary:</b> "
                f"Total records: {stats['total_records']} • "
                f"Total usage: {format_gb(stats['total_usage'])} • "
                f"Average daily: {format_gb(stats['avg_daily'])} • "
                f"Peak: {format_gb(stats['max_daily'])}"
            )
            elements.append(Paragraph(analytics_text, body_style))
            elements.append(Spacer(1, 20))

        # Footer
        elements.append(Spacer(1, 30))
        footer_style = ParagraphStyle(
            "Footer", parent=body_style,
            fontSize=8, textColor=colors.HexColor("#9CA3AF"),
            alignment=1,
        )
        elements.append(Paragraph(
            "Generated by Internet Quota Tracker • https://github.com/quota-tracker",
            footer_style,
        ))

        doc.build(elements)
        return file_path
