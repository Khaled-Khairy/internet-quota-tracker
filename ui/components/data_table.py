"""
Data Table widget — sortable, scrollable table for history and records.
"""

import customtkinter as ctk
from tkinter import ttk
from ui.theme import get_palette, FONT_FAMILY, FONT_SIZES, PADDING


class DataTable(ctk.CTkFrame):
    """A scrollable, sortable data table using Treeview."""

    def __init__(
        self,
        parent,
        columns: list[dict[str, str | int]],
        theme: str = "dark",
        row_height: int = 32,
        on_select=None,
        **kwargs,
    ):
        """
        columns: list of dicts with 'key', 'label', 'width' (optional).
        Example: [{'key': 'date', 'label': 'Date', 'width': 120}, ...]
        """
        self._palette = get_palette(theme)
        super().__init__(parent, fg_color="transparent", **kwargs)

        self._columns = columns
        self._on_select = on_select
        self._sort_column: str = ""
        self._sort_reverse: bool = False

        # Style the Treeview
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Custom.Treeview",
            background=self._palette.bg_secondary,
            foreground=self._palette.text_primary,
            fieldbackground=self._palette.bg_secondary,
            borderwidth=0,
            rowheight=row_height,
            font=(FONT_FAMILY, FONT_SIZES["sm"]),
        )
        style.configure(
            "Custom.Treeview.Heading",
            background=self._palette.bg_tertiary,
            foreground=self._palette.text_secondary,
            borderwidth=0,
            font=(FONT_FAMILY, FONT_SIZES["sm"], "bold"),
        )
        style.map(
            "Custom.Treeview",
            background=[("selected", self._palette.accent_primary)],
            foreground=[("selected", "#FFFFFF")],
        )
        style.map(
            "Custom.Treeview.Heading",
            background=[("active", self._palette.bg_hover)],
        )

        # Create treeview
        col_keys = [c["key"] for c in columns]
        self._tree = ttk.Treeview(
            self,
            columns=col_keys,
            show="headings",
            style="Custom.Treeview",
            selectmode="browse",
        )

        for col in columns:
            width = col.get("width", 120)
            self._tree.heading(
                col["key"],
                text=col["label"],
                command=lambda c=col["key"]: self._sort_by(c),
            )
            self._tree.column(col["key"], width=width, minwidth=60)

        # Scrollbar
        scrollbar = ctk.CTkScrollbar(self, command=self._tree.yview)
        self._tree.configure(yscrollcommand=scrollbar.set)

        self._tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind selection
        if on_select:
            self._tree.bind("<<TreeviewSelect>>", self._handle_select)

    def set_data(self, data: list[dict]) -> None:
        """Populate the table with data. Each dict should have keys matching column keys."""
        self._tree.delete(*self._tree.get_children())
        for row_data in data:
            values = [row_data.get(c["key"], "") for c in self._columns]
            self._tree.insert("", "end", values=values, iid=str(row_data.get("id", "")))

    def clear(self) -> None:
        """Remove all rows."""
        self._tree.delete(*self._tree.get_children())

    def get_selected(self) -> str | None:
        """Return the iid of the selected row."""
        sel = self._tree.selection()
        return sel[0] if sel else None

    def get_selected_values(self) -> dict | None:
        """Return the selected row's values as a dict."""
        sel = self.get_selected()
        if not sel:
            return None
        values = self._tree.item(sel, "values")
        return {c["key"]: v for c, v in zip(self._columns, values)}

    def _sort_by(self, column: str) -> None:
        """Sort the table by the given column."""
        if self._sort_column == column:
            self._sort_reverse = not self._sort_reverse
        else:
            self._sort_column = column
            self._sort_reverse = False

        items = [
            (self._tree.set(item, column), item)
            for item in self._tree.get_children("")
        ]

        try:
            items.sort(key=lambda t: float(t[0]), reverse=self._sort_reverse)
        except ValueError:
            items.sort(key=lambda t: t[0], reverse=self._sort_reverse)

        for index, (_, item) in enumerate(items):
            self._tree.move(item, "", index)

    def _handle_select(self, event) -> None:
        """Handle row selection."""
        if self._on_select:
            sel = self.get_selected()
            if sel:
                self._on_select(sel)
