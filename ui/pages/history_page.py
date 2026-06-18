"""
History page — view, search, filter, edit, and delete historical records.
"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from ui.components.data_table import DataTable
from utils.formatters import format_gb, format_date_display
from utils.constants import DATE_FORMAT


class HistoryPage(ctk.CTkFrame):
    """History table with search, filter, edit, and delete capabilities."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)

        self._selected_id: str | None = None
        self._build()
        self._load_data()

    def _build(self) -> None:
        """Build the history page."""
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        ctk.CTkLabel(
            container,
            text="📋 History",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x", pady=(0, PADDING["lg"]))

        # Filters row
        filter_frame = ctk.CTkFrame(
            container, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["md"],
        )
        filter_frame.pack(fill="x", pady=(0, PADDING["md"]))

        filter_inner = ctk.CTkFrame(filter_frame, fg_color="transparent")
        filter_inner.pack(fill="x", padx=PADDING["md"], pady=PADDING["sm"])

        # Quota filter
        ctk.CTkLabel(
            filter_inner, text="Quota:",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
        ).pack(side="left", padx=(0, PADDING["xs"]))

        quotas = self._app.get_active_quotas()
        quota_names = ["All"] + [qt.name for qt in quotas]
        self._quota_filter = ctk.CTkComboBox(
            filter_inner,
            values=quota_names,
            width=160,
            height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            button_color=self._palette.accent_primary,
            dropdown_fg_color=self._palette.bg_secondary,
            dropdown_text_color=self._palette.text_primary,
            command=lambda _: self._load_data(),
        )
        self._quota_filter.set("All")
        self._quota_filter.pack(side="left", padx=(0, PADDING["lg"]))

        # Date search
        ctk.CTkLabel(
            filter_inner, text="Date:",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
        ).pack(side="left", padx=(0, PADDING["xs"]))

        self._date_search = ctk.CTkEntry(
            filter_inner,
            width=130,
            height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="YYYY-MM-DD",
        )
        self._date_search.pack(side="left", padx=(0, PADDING["sm"]))

        ctk.CTkButton(
            filter_inner, text="🔍 Search",
            width=80, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_primary,
            hover_color=self._palette.accent_secondary,
            command=self._load_data,
        ).pack(side="left", padx=(0, PADDING["sm"]))

        ctk.CTkButton(
            filter_inner, text="Clear",
            width=60, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_tertiary,
            hover_color=self._palette.bg_hover,
            text_color=self._palette.text_secondary,
            command=self._clear_filters,
        ).pack(side="left")

        # Action buttons
        btn_frame = ctk.CTkFrame(filter_inner, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(
            btn_frame, text="✏️ Edit",
            width=70, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_info,
            hover_color=self._palette.accent_primary,
            command=self._edit_selected,
        ).pack(side="left", padx=(0, PADDING["xs"]))

        ctk.CTkButton(
            btn_frame, text="🗑️ Delete",
            width=80, height=32,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_danger,
            hover_color="#FF1744",
            command=self._delete_selected,
        ).pack(side="left")

        # Data table
        columns = [
            {"key": "id", "label": "ID", "width": 50},
            {"key": "date", "label": "Date", "width": 120},
            {"key": "quota", "label": "Quota", "width": 130},
            {"key": "remaining", "label": "Remaining (GB)", "width": 130},
            {"key": "usage", "label": "Daily Usage (GB)", "width": 140},
            {"key": "notes", "label": "Notes", "width": 200},
        ]

        self._table = DataTable(
            container,
            columns=columns,
            theme=self._app.theme,
            on_select=self._on_select,
        )
        self._table.pack(fill="both", expand=True)

        # Record count
        self._count_label = ctk.CTkLabel(
            container,
            text="",
            font=(FONT_FAMILY, FONT_SIZES["xs"]),
            text_color=self._palette.text_muted,
            anchor="w",
        )
        self._count_label.pack(fill="x", pady=(PADDING["xs"], 0))

    def _load_data(self) -> None:
        """Load and display records based on current filters."""
        quota_filter = self._quota_filter.get()
        date_filter = self._date_search.get().strip()

        quotas = self._app.get_active_quotas()
        quota_map = {qt.id: qt.name for qt in quotas}

        # Determine which quota IDs to show
        if quota_filter == "All":
            target_ids = [qt.id for qt in quotas]
        else:
            target_ids = [qt.id for qt in quotas if qt.name == quota_filter]

        # Build table data
        table_data: list[dict] = []

        for qid in target_ids:
            start_date = date_filter if date_filter else None
            end_date = date_filter if date_filter else None

            records = self._app.record_service.get_records_by_quota(
                qid, start_date=start_date, end_date=end_date
            )
            for rec in reversed(records):  # newest first
                table_data.append({
                    "id": str(rec.id),
                    "date": rec.record_date,
                    "quota": quota_map.get(rec.quota_type_id, "?"),
                    "remaining": f"{rec.remaining:.2f}",
                    "usage": f"{rec.daily_usage:.2f}" if rec.daily_usage is not None else "—",
                    "notes": rec.notes or "",
                })

        self._table.set_data(table_data)
        self._count_label.configure(text=f"{len(table_data)} record(s) found")

    def _on_select(self, item_id: str) -> None:
        """Handle row selection."""
        self._selected_id = item_id

    def _edit_selected(self) -> None:
        """Edit the selected record."""
        if not self._selected_id:
            messagebox.showinfo("Edit", "Please select a record first.")
            return

        record_id = int(self._selected_id)
        values = self._table.get_selected_values()
        if not values:
            return

        # Edit dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Record")
        dialog.geometry("400x300")
        dialog.transient(self)
        dialog.grab_set()

        palette = self._palette
        frame = ctk.CTkFrame(dialog, fg_color=palette.bg_primary)
        frame.pack(fill="both", expand=True, padx=PADDING["lg"], pady=PADDING["lg"])

        ctk.CTkLabel(
            frame, text="Edit Record",
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
            text_color=palette.text_primary,
        ).pack(fill="x", pady=(0, PADDING["md"]))

        ctk.CTkLabel(
            frame, text=f"Date: {values['date']}  •  Quota: {values['quota']}",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=palette.text_secondary,
        ).pack(fill="x", pady=(0, PADDING["md"]))

        ctk.CTkLabel(frame, text="Remaining (GB):",
                     font=(FONT_FAMILY, FONT_SIZES["sm"]),
                     text_color=palette.text_secondary, anchor="w").pack(fill="x")
        remaining_entry = ctk.CTkEntry(frame, height=36,
                                        fg_color=palette.bg_input,
                                        text_color=palette.text_primary,
                                        border_color=palette.border_primary)
        remaining_entry.pack(fill="x", pady=(0, PADDING["sm"]))
        remaining_entry.insert(0, values["remaining"])

        ctk.CTkLabel(frame, text="Notes:",
                     font=(FONT_FAMILY, FONT_SIZES["sm"]),
                     text_color=palette.text_secondary, anchor="w").pack(fill="x")
        notes_entry = ctk.CTkEntry(frame, height=36,
                                    fg_color=palette.bg_input,
                                    text_color=palette.text_primary,
                                    border_color=palette.border_primary)
        notes_entry.pack(fill="x", pady=(0, PADDING["md"]))
        notes_entry.insert(0, values["notes"])

        def save_edit():
            try:
                new_remaining = float(remaining_entry.get().strip())
            except ValueError:
                messagebox.showerror("Error", "Invalid number.")
                return
            new_notes = notes_entry.get().strip() or None
            self._app.record_service.update_record(record_id, remaining=new_remaining, notes=new_notes)
            dialog.destroy()
            self._load_data()

        ctk.CTkButton(
            frame, text="💾 Save", height=38,
            fg_color=palette.accent_primary,
            hover_color=palette.accent_secondary,
            command=save_edit,
        ).pack(fill="x")

    def _delete_selected(self) -> None:
        """Delete the selected record."""
        if not self._selected_id:
            messagebox.showinfo("Delete", "Please select a record first.")
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this record?"):
            self._app.record_service.delete_record(int(self._selected_id))
            self._selected_id = None
            self._load_data()

    def _clear_filters(self) -> None:
        """Reset all filters."""
        self._quota_filter.set("All")
        self._date_search.delete(0, "end")
        self._load_data()
