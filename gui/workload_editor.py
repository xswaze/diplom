from __future__ import annotations

import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import ttk

from data import SECTION_TITLES, WORK_NORMS, get_norm_definition
from models import PlanSlot, WorkEntry, quantize_hours


class WorkloadEditor(ttk.Frame):
    def __init__(self, master, on_changed):
        super().__init__(master)
        self.on_changed = on_changed
        self.slot: PlanSlot | None = None
        self.selected_entry_index: int | None = None

        self.norm_var = tk.StringVar()
        self.quantity_var = tk.StringVar(value="1")
        self.entries_view = ttk.Treeview(
            self,
            columns=("section", "title", "quantity", "hours"),
            show="headings",
            height=8,
        )
        for column, title, width in (
            ("section", "Раздел", 180),
            ("title", "Вид работы", 300),
            ("quantity", "Кол-во", 80),
            ("hours", "Часы", 80),
        ):
            self.entries_view.heading(column, text=title)
            self.entries_view.column(column, width=width, anchor=tk.W)
        self.entries_view.bind("<<TreeviewSelect>>", self._on_select)

        controls = ttk.Frame(self)
        options = [item["title"] for item in WORK_NORMS]
        self.norm_combo = ttk.Combobox(controls, textvariable=self.norm_var, values=options, state="readonly")
        ttk.Label(controls, text="Вид работы").grid(row=0, column=0, sticky="w")
        self.norm_combo.grid(row=1, column=0, sticky="ew", padx=(0, 8))
        ttk.Label(controls, text="Количество").grid(row=0, column=1, sticky="w")
        ttk.Entry(controls, textvariable=self.quantity_var, width=12).grid(row=1, column=1, sticky="w", padx=(0, 8))
        ttk.Button(controls, text="Добавить / обновить", command=self._upsert_entry).grid(row=1, column=2, sticky="w", padx=(0, 8))
        ttk.Button(controls, text="Удалить", command=self._delete_entry).grid(row=1, column=3, sticky="w")
        controls.columnconfigure(0, weight=1)

        controls.pack(fill=tk.X, pady=(0, 8))
        self.entries_view.pack(fill=tk.BOTH, expand=True)

    def bind_slot(self, slot: PlanSlot | None) -> None:
        self.slot = slot
        self.selected_entry_index = None
        self._refresh()

    def _refresh(self) -> None:
        for item in self.entries_view.get_children():
            self.entries_view.delete(item)
        if not self.slot:
            return
        for index, entry in enumerate(self.slot.work_entries):
            self.entries_view.insert(
                "",
                tk.END,
                iid=str(index),
                values=(
                    SECTION_TITLES.get(entry.section, entry.section),
                    entry.title,
                    str(entry.quantity),
                    str(entry.hours),
                ),
            )

    def _upsert_entry(self) -> None:
        if not self.slot or not self.norm_var.get():
            return
        definition = next(item for item in WORK_NORMS if item["title"] == self.norm_var.get())
        try:
            quantity = quantize_hours(Decimal(self.quantity_var.get().replace(",", ".")))
        except (InvalidOperation, ValueError):
            quantity = Decimal("1.00")
            self.quantity_var.set("1")
        entry = WorkEntry(
            norm_id=definition["id"],
            section=definition["section"],
            title=definition["title"],
            quantity=quantity,
            rate_per_unit=definition.get("rate_per_unit", Decimal("0")),
            max_hours=definition.get("max_hours"),
            notes=definition.get("unit_label", ""),
        )
        if self.selected_entry_index is None:
            self.slot.work_entries.append(entry)
        else:
            self.slot.work_entries[self.selected_entry_index] = entry
        self._refresh()
        self.on_changed()

    def _delete_entry(self) -> None:
        if self.slot is None or self.selected_entry_index is None:
            return
        self.slot.work_entries.pop(self.selected_entry_index)
        self.selected_entry_index = None
        self._refresh()
        self.on_changed()

    def _on_select(self, _event=None) -> None:
        selection = self.entries_view.selection()
        if not selection or not self.slot:
            self.selected_entry_index = None
            return
        self.selected_entry_index = int(selection[0])
        entry = self.slot.work_entries[self.selected_entry_index]
        definition = get_norm_definition(entry.norm_id)
        self.norm_var.set(definition["title"])
        self.quantity_var.set(str(entry.quantity))
