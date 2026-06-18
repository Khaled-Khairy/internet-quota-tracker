"""
CSV/Excel import service.
"""

import csv
import os
from datetime import datetime
from typing import Optional

from database.connection import DatabaseManager
from services.record_service import RecordService
from services.quota_service import QuotaService
from utils.constants import DATE_FORMAT


class ImportService:
    """Import data from CSV or Excel files."""

    def __init__(
        self,
        db: DatabaseManager,
        record_service: RecordService,
        quota_service: QuotaService,
    ) -> None:
        self._db = db
        self._record_service = record_service
        self._quota_service = quota_service

    def import_csv(
        self, file_path: str, profile_id: int
    ) -> dict[str, int | list[str]]:
        """
        Import records from a CSV file.

        Expected CSV format:
            Date,Main,PS
            2026-06-01,120,35
            2026-06-02,118,34

        Where column headers (except Date) match quota type names.
        Values are REMAINING quota in GB.

        Returns {'imported': N, 'skipped': N, 'errors': [...]}.
        """
        if not os.path.exists(file_path):
            return {"imported": 0, "skipped": 0, "errors": ["File not found."]}

        quotas = self._quota_service.get_by_profile(profile_id)
        quota_map: dict[str, int] = {}
        for q in quotas:
            # Match by exact name or by short name (e.g. "Main" matches "Main Quota")
            quota_map[q.name.lower()] = q.id
            short = q.name.replace(" Quota", "").lower()
            quota_map[short] = q.id

        imported = 0
        skipped = 0
        errors: list[str] = []

        try:
            with open(file_path, "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    return {"imported": 0, "skipped": 0, "errors": ["Empty or invalid CSV."]}

                # Find the date column
                date_col = None
                for col in reader.fieldnames:
                    if col.strip().lower() in ("date", "record_date", "day"):
                        date_col = col
                        break

                if date_col is None:
                    return {"imported": 0, "skipped": 0, "errors": ["No 'Date' column found."]}

                # Map remaining columns to quota types
                col_quota: dict[str, int] = {}
                for col in reader.fieldnames:
                    if col == date_col:
                        continue
                    key = col.strip().lower()
                    if key in quota_map:
                        col_quota[col] = quota_map[key]

                if not col_quota:
                    return {
                        "imported": 0,
                        "skipped": 0,
                        "errors": [
                            f"No matching quota types found. "
                            f"CSV columns: {reader.fieldnames}. "
                            f"Available quotas: {[q.name for q in quotas]}"
                        ],
                    }

                for row_num, row in enumerate(reader, start=2):
                    date_str = row.get(date_col, "").strip()
                    try:
                        datetime.strptime(date_str, DATE_FORMAT)
                    except ValueError:
                        errors.append(f"Row {row_num}: Invalid date '{date_str}'")
                        skipped += 1
                        continue

                    for col, quota_id in col_quota.items():
                        val_str = row.get(col, "").strip()
                        if not val_str:
                            continue
                        try:
                            remaining = float(val_str)
                        except ValueError:
                            errors.append(f"Row {row_num}, {col}: Invalid number '{val_str}'")
                            skipped += 1
                            continue

                        quota = next((q for q in quotas if q.id == quota_id), None)
                        self._record_service.add_record(
                            quota_type_id=quota_id,
                            record_date=date_str,
                            remaining=remaining,
                            quota_type=quota,
                        )
                        imported += 1

        except Exception as e:
            errors.append(f"File read error: {str(e)}")

        return {"imported": imported, "skipped": skipped, "errors": errors}

    def import_excel(
        self, file_path: str, profile_id: int
    ) -> dict[str, int | list[str]]:
        """
        Import records from an Excel file (.xlsx).
        Same format as CSV import.
        """
        try:
            import pandas as pd
        except ImportError:
            return {"imported": 0, "skipped": 0, "errors": ["pandas not installed."]}

        if not os.path.exists(file_path):
            return {"imported": 0, "skipped": 0, "errors": ["File not found."]}

        try:
            # Save as temp CSV and use CSV importer
            df = pd.read_excel(file_path)
            temp_csv = file_path + ".tmp.csv"
            df.to_csv(temp_csv, index=False)
            result = self.import_csv(temp_csv, profile_id)
            os.remove(temp_csv)
            return result
        except Exception as e:
            return {"imported": 0, "skipped": 0, "errors": [str(e)]}
