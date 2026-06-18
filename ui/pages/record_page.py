"""
Record page — daily quota recording form.
"""

import customtkinter as ctk
from datetime import datetime
from tkinter import messagebox

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from utils.constants import DATE_FORMAT
from utils.validators import validate_remaining, validate_date
from utils.formatters import format_gb


class RecordPage(ctk.CTkFrame):
    """Daily recording form for entering remaining quota values."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)
        self._entries: dict[int, ctk.CTkEntry] = {}
        self._note_entries: dict[int, ctk.CTkEntry] = {}
        self._build()

    def _build(self) -> None:
        """Build the recording form."""
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=self._palette.bg_tertiary,
        )
        scroll.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        ctk.CTkLabel(
            scroll,
            text="📝 Daily Recording",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x", pady=(0, PADDING["sm"]))

        ctk.CTkLabel(
            scroll,
            text="Enter your current remaining quota for each category.",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_secondary,
            anchor="w",
        ).pack(fill="x", pady=(0, PADDING["lg"]))

        # Form card
        form_card = ctk.CTkFrame(
            scroll, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        form_card.pack(fill="x", pady=(0, PADDING["lg"]))

        form_inner = ctk.CTkFrame(form_card, fg_color="transparent")
        form_inner.pack(fill="x", padx=PADDING["2xl"], pady=PADDING["xl"])

        # Date field
        date_frame = ctk.CTkFrame(form_inner, fg_color="transparent")
        date_frame.pack(fill="x", pady=(0, PADDING["lg"]))

        ctk.CTkLabel(
            date_frame,
            text="📅 Date",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x")

        self._date_entry = ctk.CTkEntry(
            date_frame,
            height=40,
            font=(FONT_FAMILY, FONT_SIZES["md"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="YYYY-MM-DD",
        )
        self._date_entry.pack(fill="x", pady=(PADDING["xs"], 0))
        self._date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))

        # Separator
        ctk.CTkFrame(form_inner, fg_color=self._palette.border_primary, height=1).pack(
            fill="x", pady=PADDING["md"]
        )

        # Quota entries
        quotas = self._app.get_active_quotas()
        for qt in quotas:
            self._build_quota_entry(form_inner, qt)

        # Buttons
        btn_frame = ctk.CTkFrame(form_inner, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(PADDING["lg"], 0))

        ctk.CTkButton(
            btn_frame,
            text="💾 Save Record",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            height=44,
            fg_color=self._palette.accent_primary,
            hover_color=self._palette.accent_secondary,
            corner_radius=RADIUS["md"],
            command=self._save,
        ).pack(side="left", padx=(0, PADDING["md"]))

        ctk.CTkButton(
            btn_frame,
            text="🔄 Clear",
            font=(FONT_FAMILY, FONT_SIZES["md"]),
            height=44,
            fg_color=self._palette.bg_tertiary,
            hover_color=self._palette.bg_hover,
            text_color=self._palette.text_secondary,
            corner_radius=RADIUS["md"],
            command=self._clear,
        ).pack(side="left")

        # Status label
        self._status = ctk.CTkLabel(
            scroll,
            text="",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.accent_success,
        )
        self._status.pack(fill="x", pady=PADDING["sm"])

        # Yesterday's values (reference)
        self._build_reference(scroll)

    def _build_quota_entry(self, parent, qt) -> None:
        """Build an entry row for a quota type."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=PADDING["sm"])

        # Label with capacity info
        label_frame = ctk.CTkFrame(frame, fg_color="transparent")
        label_frame.pack(fill="x")

        ctk.CTkLabel(
            label_frame,
            text=f"📦 {qt.name}",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(side="left")

        ctk.CTkLabel(
            label_frame,
            text=f"(Total: {format_gb(qt.total_capacity)})",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_muted,
            anchor="e",
        ).pack(side="right")

        # Entry fields row
        entry_row = ctk.CTkFrame(frame, fg_color="transparent")
        entry_row.pack(fill="x", pady=(PADDING["xs"], 0))

        # Remaining entry
        entry = ctk.CTkEntry(
            entry_row,
            height=40,
            width=200,
            font=(FONT_FAMILY, FONT_SIZES["md"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="Remaining GB",
        )
        entry.pack(side="left", padx=(0, PADDING["md"]))
        self._entries[qt.id] = entry

        ctk.CTkLabel(
            entry_row,
            text="GB",
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            text_color=self._palette.text_muted,
        ).pack(side="left", padx=(0, PADDING["lg"]))

        # Notes entry
        ctk.CTkLabel(
            entry_row,
            text="📝",
            font=(FONT_FAMILY, FONT_SIZES["md"]),
        ).pack(side="left", padx=(0, PADDING["xs"]))

        note_entry = ctk.CTkEntry(
            entry_row,
            height=40,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="Optional note...",
        )
        note_entry.pack(side="left", fill="x", expand=True)
        self._note_entries[qt.id] = note_entry

    def _build_reference(self, parent) -> None:
        """Show yesterday's values as reference."""
        quotas = self._app.get_active_quotas()
        if not quotas:
            return

        ref_card = ctk.CTkFrame(
            parent, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        ref_card.pack(fill="x")

        ref_inner = ctk.CTkFrame(ref_card, fg_color="transparent")
        ref_inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            ref_inner,
            text="📋 Recent Values (Reference)",
            font=(FONT_FAMILY, FONT_SIZES["md"], "bold"),
            text_color=self._palette.text_primary,
            anchor="w",
        ).pack(fill="x", pady=(0, PADDING["sm"]))

        for qt in quotas:
            latest = self._app.record_service.get_latest_record(qt.id)
            if latest:
                text = (
                    f"{qt.name}: {format_gb(latest.remaining)} remaining "
                    f"(recorded {latest.record_date})"
                )
                if latest.daily_usage is not None:
                    text += f"  •  Usage: {format_gb(latest.daily_usage)}"
            else:
                text = f"{qt.name}: No records yet"

            ctk.CTkLabel(
                ref_inner,
                text=text,
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                text_color=self._palette.text_secondary,
                anchor="w",
            ).pack(fill="x", pady=1)

    def _save(self) -> None:
        """Validate and save all quota entries."""
        date_str = self._date_entry.get().strip()
        valid, err, date_str = validate_date(date_str)
        if not valid:
            messagebox.showerror("Validation Error", err)
            return

        quotas = self._app.get_active_quotas()
        saved = 0
        alerts_triggered = []

        for qt in quotas:
            entry = self._entries.get(qt.id)
            if not entry:
                continue

            val_str = entry.get().strip()
            if not val_str:
                continue

            valid, err, remaining = validate_remaining(val_str, qt.total_capacity)
            if not valid:
                messagebox.showerror(f"Validation Error — {qt.name}", err)
                return

            note_entry = self._note_entries.get(qt.id)
            notes = note_entry.get().strip() if note_entry else None

            self._app.record_service.add_record(
                quota_type_id=qt.id,
                record_date=date_str,
                remaining=remaining,
                notes=notes if notes else None,
                quota_type=qt,
            )
            saved += 1

            # Check alerts
            alerts = self._app.alert_service.check_and_notify(qt, remaining)
            alerts_triggered.extend(alerts)

        if saved > 0:
            self._status.configure(
                text=f"✅ Saved {saved} record(s) for {date_str}",
                text_color=self._palette.accent_success,
            )
        else:
            self._status.configure(
                text="⚠️ No values entered.",
                text_color=self._palette.accent_warning,
            )

    def _clear(self) -> None:
        """Clear all entry fields."""
        self._date_entry.delete(0, "end")
        self._date_entry.insert(0, datetime.now().strftime(DATE_FORMAT))
        for entry in self._entries.values():
            entry.delete(0, "end")
        for entry in self._note_entries.values():
            entry.delete(0, "end")
        self._status.configure(text="")
