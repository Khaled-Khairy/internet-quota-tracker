"""
Settings page — ISP profiles, quotas, goals, theme, and backup management.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog

from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING, RADIUS
from utils.constants import DEFAULT_ISPS
from utils.validators import validate_not_empty, validate_positive_float, validate_reset_day
from utils.formatters import format_gb


class SettingsPage(ctk.CTkFrame):
    """Settings page for profiles, quotas, goals, backup, and theme."""

    def __init__(self, parent, app) -> None:
        self._app = app
        self._palette = get_palette(app.theme)
        super().__init__(parent, fg_color=self._palette.bg_primary)
        self._build()

    def _build(self) -> None:
        """Build the settings page."""
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=self._palette.bg_tertiary,
        )
        scroll.pack(fill="both", expand=True, padx=PADDING["xl"], pady=PADDING["lg"])

        # Header
        ctk.CTkLabel(
            scroll, text="⚙️ Settings",
            font=(FONT_FAMILY, FONT_SIZES["2xl"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["lg"]))

        self._build_profile_section(scroll)
        self._build_quota_section(scroll)
        self._build_goal_section(scroll)
        self._build_backup_section(scroll)

    # ==============================================================
    # ISP Profiles
    # ==============================================================

    def _build_profile_section(self, parent) -> None:
        """Build ISP profile management section."""
        section = self._section(parent, "🏢 ISP Profiles")

        profiles = self._app.profile_service.get_all()
        active_id = self._app.get_active_profile_id()

        for p in profiles:
            row = ctk.CTkFrame(section, fg_color="transparent")
            row.pack(fill="x", pady=2)

            is_active = p.id == active_id
            badge = " ✅ Active" if is_active else ""

            ctk.CTkLabel(
                row, text=f"  {p.name}{badge}",
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                text_color=self._palette.text_primary, anchor="w",
            ).pack(side="left", fill="x", expand=True)

            if not is_active:
                ctk.CTkButton(
                    row, text="Set Active", width=80, height=28,
                    font=(FONT_FAMILY, FONT_SIZES["xs"]),
                    fg_color=self._palette.accent_primary,
                    hover_color=self._palette.accent_secondary,
                    command=lambda pid=p.id: self._set_active_profile(pid),
                ).pack(side="right", padx=PADDING["xs"])

            ctk.CTkButton(
                row, text="🗑️", width=32, height=28,
                font=(FONT_FAMILY, FONT_SIZES["xs"]),
                fg_color=self._palette.accent_danger,
                hover_color="#FF1744",
                command=lambda pid=p.id: self._delete_profile(pid),
            ).pack(side="right")

        # Add profile
        add_row = ctk.CTkFrame(section, fg_color="transparent")
        add_row.pack(fill="x", pady=(PADDING["md"], 0))

        self._new_profile_entry = ctk.CTkEntry(
            add_row, height=32, width=160,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="Profile name...",
        )
        self._new_profile_entry.pack(side="left", padx=(0, PADDING["sm"]))

        # Quick-add Egyptian ISPs
        for isp in DEFAULT_ISPS:
            if not self._app.profile_service.exists(isp):
                ctk.CTkButton(
                    add_row, text=f"+ {isp}", width=70, height=28,
                    font=(FONT_FAMILY, FONT_SIZES["xs"]),
                    fg_color=self._palette.bg_tertiary,
                    hover_color=self._palette.accent_primary,
                    text_color=self._palette.text_secondary,
                    command=lambda name=isp: self._add_profile(name),
                ).pack(side="left", padx=2)

        ctk.CTkButton(
            add_row, text="+ Add", width=60, height=28,
            font=(FONT_FAMILY, FONT_SIZES["xs"]),
            fg_color=self._palette.accent_success,
            hover_color="#26a641",
            command=lambda: self._add_profile(self._new_profile_entry.get()),
        ).pack(side="left", padx=PADDING["xs"])

    def _set_active_profile(self, profile_id: int) -> None:
        self._app.settings_service.set_default_profile_id(profile_id)
        self._rebuild()

    def _delete_profile(self, profile_id: int) -> None:
        if messagebox.askyesno("Delete Profile", "Delete this profile and all its data?"):
            self._app.profile_service.delete(profile_id)
            self._rebuild()

    def _add_profile(self, name: str) -> None:
        valid, err = validate_not_empty(name, "Profile name")
        if not valid:
            messagebox.showerror("Error", err)
            return
        if self._app.profile_service.exists(name.strip()):
            messagebox.showinfo("Info", f"Profile '{name.strip()}' already exists.")
            return
        self._app.profile_service.create(name.strip())
        self._rebuild()

    # ==============================================================
    # Quota Types
    # ==============================================================

    def _build_quota_section(self, parent) -> None:
        """Build quota type management section."""
        section = self._section(parent, "📦 Quota Types")

        profile_id = self._app.get_active_profile_id()
        quotas = self._app.quota_service.get_by_profile(profile_id)

        for qt in quotas:
            row = ctk.CTkFrame(section, fg_color="transparent")
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row,
                text=f"  {qt.name}  •  {format_gb(qt.total_capacity)}  •  Reset day: {qt.reset_day}",
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                text_color=self._palette.text_primary, anchor="w",
            ).pack(side="left", fill="x", expand=True)

            ctk.CTkButton(
                row, text="✏️", width=32, height=28,
                font=(FONT_FAMILY, FONT_SIZES["xs"]),
                fg_color=self._palette.accent_info,
                hover_color=self._palette.accent_primary,
                command=lambda qid=qt.id: self._edit_quota(qid),
            ).pack(side="right", padx=2)

            ctk.CTkButton(
                row, text="🗑️", width=32, height=28,
                font=(FONT_FAMILY, FONT_SIZES["xs"]),
                fg_color=self._palette.accent_danger,
                hover_color="#FF1744",
                command=lambda qid=qt.id: self._delete_quota(qid),
            ).pack(side="right")

        # Add quota form
        add_frame = ctk.CTkFrame(section, fg_color="transparent")
        add_frame.pack(fill="x", pady=(PADDING["md"], 0))

        self._qt_name = ctk.CTkEntry(
            add_frame, height=32, width=140,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="Name",
        )
        self._qt_name.pack(side="left", padx=(0, PADDING["xs"]))

        self._qt_capacity = ctk.CTkEntry(
            add_frame, height=32, width=90,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="GB",
        )
        self._qt_capacity.pack(side="left", padx=(0, PADDING["xs"]))

        self._qt_reset = ctk.CTkEntry(
            add_frame, height=32, width=60,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="Day",
        )
        self._qt_reset.insert(0, "1")
        self._qt_reset.pack(side="left", padx=(0, PADDING["xs"]))

        ctk.CTkButton(
            add_frame, text="+ Add Quota", width=90, height=28,
            font=(FONT_FAMILY, FONT_SIZES["xs"]),
            fg_color=self._palette.accent_success,
            hover_color="#26a641",
            command=self._add_quota,
        ).pack(side="left")

    def _add_quota(self) -> None:
        name = self._qt_name.get().strip()
        valid, err = validate_not_empty(name, "Quota name")
        if not valid:
            messagebox.showerror("Error", err)
            return

        valid, err, capacity = validate_positive_float(self._qt_capacity.get(), "Capacity")
        if not valid:
            messagebox.showerror("Error", err)
            return

        valid, err, reset_day = validate_reset_day(self._qt_reset.get())
        if not valid:
            messagebox.showerror("Error", err)
            return

        self._app.quota_service.create(
            self._app.get_active_profile_id(), name, capacity, reset_day
        )
        self._rebuild()

    def _edit_quota(self, quota_id: int) -> None:
        qt = self._app.quota_service.get_by_id(quota_id)
        if not qt:
            return

        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Quota")
        dialog.geometry("400x350")
        dialog.transient(self)
        dialog.grab_set()

        frame = ctk.CTkFrame(dialog, fg_color=self._palette.bg_primary)
        frame.pack(fill="both", expand=True, padx=PADDING["lg"], pady=PADDING["lg"])

        ctk.CTkLabel(frame, text="Edit Quota Type",
                     font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
                     text_color=self._palette.text_primary).pack(fill="x", pady=(0, PADDING["md"]))

        fields = {}
        for label, key, default in [
            ("Name:", "name", qt.name),
            ("Capacity (GB):", "capacity", str(qt.total_capacity)),
            ("Reset Day (1-28):", "reset_day", str(qt.reset_day)),
        ]:
            ctk.CTkLabel(frame, text=label,
                         font=(FONT_FAMILY, FONT_SIZES["sm"]),
                         text_color=self._palette.text_secondary, anchor="w").pack(fill="x")
            entry = ctk.CTkEntry(frame, height=36,
                                  fg_color=self._palette.bg_input,
                                  text_color=self._palette.text_primary,
                                  border_color=self._palette.border_primary)
            entry.insert(0, default)
            entry.pack(fill="x", pady=(0, PADDING["sm"]))
            fields[key] = entry

        def save():
            self._app.quota_service.update(
                quota_id,
                name=fields["name"].get().strip(),
                total_capacity=float(fields["capacity"].get()),
                reset_day=int(fields["reset_day"].get()),
            )
            dialog.destroy()
            self._rebuild()

        ctk.CTkButton(frame, text="💾 Save", height=38,
                      fg_color=self._palette.accent_primary,
                      hover_color=self._palette.accent_secondary,
                      command=save).pack(fill="x", pady=(PADDING["md"], 0))

    def _delete_quota(self, quota_id: int) -> None:
        if messagebox.askyesno("Delete Quota", "Delete this quota and all its records?"):
            self._app.quota_service.delete(quota_id)
            self._rebuild()

    # ==============================================================
    # Goals
    # ==============================================================

    def _build_goal_section(self, parent) -> None:
        """Build goals management section."""
        section = self._section(parent, "🎯 Goals")

        goals = self._app.goal_service.get_all(active_only=False)
        quotas = self._app.get_active_quotas()
        qt_map = {qt.id: qt.name for qt in quotas}

        for g in goals:
            row = ctk.CTkFrame(section, fg_color="transparent")
            row.pack(fill="x", pady=2)

            status = "✅" if g.is_active else "❌"
            qt_name = qt_map.get(g.quota_type_id, "?")
            ctk.CTkLabel(
                row,
                text=f"  {status}  {g.description}  ({qt_name}, {g.target_value} GB/{g.period})",
                font=(FONT_FAMILY, FONT_SIZES["sm"]),
                text_color=self._palette.text_primary, anchor="w",
            ).pack(side="left", fill="x", expand=True)

            ctk.CTkButton(
                row, text="🗑️", width=32, height=28,
                fg_color=self._palette.accent_danger,
                hover_color="#FF1744",
                command=lambda gid=g.id: self._delete_goal(gid),
            ).pack(side="right")

        # Add goal
        add_frame = ctk.CTkFrame(section, fg_color="transparent")
        add_frame.pack(fill="x", pady=(PADDING["md"], 0))

        self._goal_desc = ctk.CTkEntry(
            add_frame, height=32, width=200,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="e.g. Use less than 4 GB/day",
        )
        self._goal_desc.pack(side="left", padx=(0, PADDING["xs"]))

        self._goal_value = ctk.CTkEntry(
            add_frame, height=32, width=60,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            placeholder_text="GB",
        )
        self._goal_value.pack(side="left", padx=(0, PADDING["xs"]))

        self._goal_period = ctk.CTkComboBox(
            add_frame, values=["daily", "weekly", "monthly"],
            width=90, height=32,
            font=(FONT_FAMILY, FONT_SIZES["xs"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            button_color=self._palette.accent_primary,
            dropdown_fg_color=self._palette.bg_secondary,
            dropdown_text_color=self._palette.text_primary,
        )
        self._goal_period.set("daily")
        self._goal_period.pack(side="left", padx=(0, PADDING["xs"]))

        self._goal_quota = ctk.CTkComboBox(
            add_frame, values=[qt.name for qt in quotas] if quotas else ["—"],
            width=130, height=32,
            font=(FONT_FAMILY, FONT_SIZES["xs"]),
            fg_color=self._palette.bg_input,
            text_color=self._palette.text_primary,
            border_color=self._palette.border_primary,
            button_color=self._palette.accent_primary,
            dropdown_fg_color=self._palette.bg_secondary,
            dropdown_text_color=self._palette.text_primary,
        )
        if quotas:
            self._goal_quota.set(quotas[0].name)
        self._goal_quota.pack(side="left", padx=(0, PADDING["xs"]))

        ctk.CTkButton(
            add_frame, text="+ Add Goal", width=80, height=28,
            font=(FONT_FAMILY, FONT_SIZES["xs"]),
            fg_color=self._palette.accent_success,
            hover_color="#26a641",
            command=self._add_goal,
        ).pack(side="left")

    def _add_goal(self) -> None:
        desc = self._goal_desc.get().strip()
        if not desc:
            messagebox.showerror("Error", "Description required.")
            return
        try:
            val = float(self._goal_value.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid target value.")
            return

        period = self._goal_period.get()
        qt_name = self._goal_quota.get()
        quotas = self._app.get_active_quotas()
        qt = next((q for q in quotas if q.name == qt_name), None)
        if not qt:
            return

        self._app.goal_service.create(qt.id, desc, val, period)
        self._rebuild()

    def _delete_goal(self, goal_id: int) -> None:
        self._app.goal_service.delete(goal_id)
        self._rebuild()

    # ==============================================================
    # Backup
    # ==============================================================

    def _build_backup_section(self, parent) -> None:
        """Build backup management section."""
        section = self._section(parent, "💾 Backup & Restore")

        btn_row = ctk.CTkFrame(section, fg_color="transparent")
        btn_row.pack(fill="x", pady=(0, PADDING["md"]))

        ctk.CTkButton(
            btn_row, text="📦 Create Backup Now",
            height=36, font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_primary,
            hover_color=self._palette.accent_secondary,
            command=self._create_backup,
        ).pack(side="left", padx=(0, PADDING["md"]))

        ctk.CTkButton(
            btn_row, text="📂 Restore from Backup",
            height=36, font=(FONT_FAMILY, FONT_SIZES["sm"]),
            fg_color=self._palette.accent_warning,
            hover_color="#d97706",
            command=self._restore_backup,
        ).pack(side="left")

        # List backups
        backups = self._app.backup_service.list_backups()
        if backups:
            ctk.CTkLabel(
                section, text=f"📋 Available Backups ({len(backups)}):",
                font=(FONT_FAMILY, FONT_SIZES["sm"], "bold"),
                text_color=self._palette.text_secondary, anchor="w",
            ).pack(fill="x", pady=(0, PADDING["xs"]))

            for b in backups[:10]:  # Show last 10
                ctk.CTkLabel(
                    section,
                    text=f"  📄 {b['filename']}  ({b['size']})",
                    font=(FONT_FAMILY, FONT_SIZES["xs"]),
                    text_color=self._palette.text_muted, anchor="w",
                ).pack(fill="x")

    def _create_backup(self) -> None:
        path = self._app.backup_service.create_backup(label="manual")
        messagebox.showinfo("Backup Created", f"Backup saved to:\n{path}")

    def _restore_backup(self) -> None:
        file_path = filedialog.askopenfilename(
            filetypes=[("SQLite Database", "*.db")],
            initialdir=self._app.backup_service.backup_dir,
        )
        if not file_path:
            return
        if messagebox.askyesno("Restore Backup",
                                "This will replace ALL current data. Continue?"):
            success = self._app.backup_service.restore_backup(file_path)
            if success:
                messagebox.showinfo("Restored", "Database restored. Please restart the app.")
            else:
                messagebox.showerror("Error", "Failed to restore backup.")

    # ==============================================================
    # Helpers
    # ==============================================================

    def _section(self, parent, title: str) -> ctk.CTkFrame:
        """Create a settings section card."""
        card = ctk.CTkFrame(
            parent, fg_color=self._palette.bg_card,
            corner_radius=RADIUS["lg"],
            border_width=1, border_color=self._palette.border_primary,
        )
        card.pack(fill="x", pady=(0, PADDING["lg"]))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=PADDING["xl"], pady=PADDING["lg"])

        ctk.CTkLabel(
            inner, text=title,
            font=(FONT_FAMILY, FONT_SIZES["lg"], "bold"),
            text_color=self._palette.text_primary, anchor="w",
        ).pack(fill="x", pady=(0, PADDING["md"]))

        return inner

    def _rebuild(self) -> None:
        """Rebuild the entire settings page."""
        for w in self.winfo_children():
            w.destroy()
        self._build()
