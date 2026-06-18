"""
CSV export service.
"""

import csv
import os
from datetime import datetime

from database.connection import DatabaseManager
from services.quota_service import QuotaService
from utils.constants import DATE_FORMAT


class ExportService:
    """Export data to CSV format."""

    def __init__(self, db: DatabaseManager, quota_service: QuotaService) -> None:
        self._db = db
        self._quota_service = quota_service

    def export_csv(
        self,
        file_path: str,
        profile_id: int,
        start_date: str | None = None,
        end_date: str | None = None,
    ) -> dict[str, int | str]:
        """
        Export records to CSV in the standard import format.
        Returns {'rows': N, 'path': file_path}.
        """
        quotas = self._quota_service.get_by_profile(profile_id)
        if not quotas:
            return {"rows": 0, "path": file_path, "error": "No quotas found."}

        # Build query to pivot data
        quota_ids = [q.id for q in quotas]
        placeholders = ",".join("?" * len(quota_ids))

        sql = f"""
            SELECT record_date, quota_type_id, remaining, daily_usage, notes
            FROM daily_records
            WHERE quota_type_id IN ({placeholders})
        """
        params: list = list(quota_ids)

        if start_date:
            sql += " AND record_date >= ?"
            params.append(start_date)
        if end_date:
            sql += " AND record_date <= ?"
            params.append(end_date)

        sql += " ORDER BY record_date ASC, quota_type_id ASC"
        rows = self._db.fetch_all(sql, tuple(params))

        # Group by date
        date_data: dict[str, dict] = {}
        for row in rows:
            d = row["record_date"]
            if d not in date_data:
                date_data[d] = {}
            date_data[d][row["quota_type_id"]] = {
                "remaining": row["remaining"],
                "usage": row["daily_usage"],
                "notes": row["notes"],
            }

        # Write CSV
        os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)

        quota_name_map = {q.id: q.name.replace(" Quota", "") for q in quotas}
        headers = ["Date"]
        for q in quotas:
            short = q.name.replace(" Quota", "")
            headers.extend([short, f"{short} Usage"])
        headers.append("Notes")

        row_count = 0
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)

            for date_str in sorted(date_data.keys()):
                csv_row = [date_str]
                notes_parts = []
                for q in quotas:
                    data = date_data[date_str].get(q.id, {})
                    csv_row.append(f"{data.get('remaining', '')}")
                    usage = data.get("usage")
                    csv_row.append(f"{usage:.2f}" if usage is not None else "")
                    if data.get("notes"):
                        notes_parts.append(data["notes"])
                csv_row.append("; ".join(notes_parts))
                writer.writerow(csv_row)
                row_count += 1

        return {"rows": row_count, "path": file_path}
