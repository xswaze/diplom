from __future__ import annotations

import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import ttk

from core import calculate_plan, split_teacher_load
from data import DEFAULT_POSITIONS
from models import TeacherProfile, format_decimal, quantize_hours

from .workload_editor import WorkloadEditor


class TeacherPanel(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.profile: TeacherProfile | None = None
        self.slot_index: int = 0

        self.rate_var = tk.StringVar(value="1.0")
        self.position_var = tk.StringVar(value=DEFAULT_POSITIONS[1])
        self.year_var = tk.StringVar()
        self.slot_var = tk.StringVar()
        self.summary_var = tk.StringVar(value="Выберите преподавателя.")
        self.teacher_var = tk.StringVar(value="Преподаватель не выбран")

        header = ttk.LabelFrame(self, text="Параметры преподавателя")
        ttk.Label(header, textvariable=self.teacher_var).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        ttk.Label(header, text="Суммарная ставка").grid(row=1, column=0, sticky="w")
        ttk.Entry(header, textvariable=self.rate_var, width=12).grid(row=2, column=0, sticky="w", padx=(0, 8))
        ttk.Label(header, text="Должность").grid(row=1, column=1, sticky="w")
        ttk.Combobox(header, textvariable=self.position_var, values=DEFAULT_POSITIONS, state="readonly").grid(
            row=2, column=1, sticky="ew", padx=(0, 8)
        )
        ttk.Label(header, text="Учебный год").grid(row=1, column=2, sticky="w")
        ttk.Entry(header, textvariable=self.year_var, width=18).grid(row=2, column=2, sticky="w", padx=(0, 8))
        ttk.Button(header, text="Применить", command=self._apply_settings).grid(row=2, column=3, sticky="w")
        header.columnconfigure(1, weight=1)
        header.pack(fill=tk.X, pady=(0, 8))

        slot_frame = ttk.LabelFrame(self, text="Слоты ИП")
        self.slot_combo = ttk.Combobox(slot_frame, textvariable=self.slot_var, state="readonly")
        self.slot_combo.bind("<<ComboboxSelected>>", self._on_slot_changed)
        self.slot_combo.pack(fill=tk.X, padx=8, pady=8)
        slot_frame.pack(fill=tk.X, pady=(0, 8))

        self.workload_editor = WorkloadEditor(self, on_changed=self._recalculate_summary)
        self.workload_editor.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        summary = ttk.LabelFrame(self, text="Итоги и предупреждения")
        ttk.Label(summary, textvariable=self.summary_var, justify=tk.LEFT).pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        summary.pack(fill=tk.BOTH, expand=False)

    def bind_profile(self, profile: TeacherProfile | None) -> None:
        self.profile = profile
        self.slot_index = 0
        if profile is None:
            self.teacher_var.set("Преподаватель не выбран")
            self.rate_var.set("1.0")
            self.position_var.set(DEFAULT_POSITIONS[1])
            self.year_var.set("")
            self.slot_combo.configure(values=[])
            self.slot_var.set("")
            self.workload_editor.bind_slot(None)
            self.summary_var.set("Выберите преподавателя.")
            return

        self.teacher_var.set(f"Настройка преподавателя: {profile.workload.teacher_name}")
        self.rate_var.set(format_decimal(profile.workload.rate))
        self.position_var.set(profile.workload.position)
        self.year_var.set(profile.workload.academic_year)
        self._rebuild_slots()

    def save_current_settings(self) -> None:
        if self.profile is not None:
            self._apply_settings()

    def get_current_slot(self):
        if not self.profile or not self.profile.slots:
            return None
        return self.profile.slots[self.slot_index]

    def _apply_settings(self) -> None:
        if not self.profile:
            return
        try:
            rate = quantize_hours(Decimal(self.rate_var.get().replace(",", ".")))
        except (InvalidOperation, ValueError):
            rate = Decimal("1.0")
            self.rate_var.set("1.0")
        else:
            self.rate_var.set(format_decimal(rate))
        self.profile.workload.rate = rate
        self.profile.workload.position = self.position_var.get() or DEFAULT_POSITIONS[1]
        self.profile.workload.academic_year = self.year_var.get().strip()
        self._rebuild_slots()

    def _rebuild_slots(self) -> None:
        if not self.profile:
            return
        old_entries = {
            slot.slot_index: list(slot.work_entries)
            for slot in self.profile.slots
        }
        slots = split_teacher_load(self.profile.workload, self.profile.workload.rate)
        for slot in slots:
            slot.position = self.profile.workload.position
            slot.academic_year = self.profile.workload.academic_year
            if slot.slot_index in old_entries:
                slot.work_entries = old_entries[slot.slot_index]
        self.profile.slots = slots
        values = [slot.display_name() for slot in slots]
        self.slot_combo.configure(values=values)
        self.slot_index = min(self.slot_index, max(len(values) - 1, 0))
        self.slot_var.set(values[self.slot_index] if values else "")
        self.workload_editor.bind_slot(self.get_current_slot())
        self._recalculate_summary()

    def _on_slot_changed(self, _event=None) -> None:
        if not self.profile:
            return
        values = list(self.slot_combo.cget("values"))
        if self.slot_var.get() in values:
            self.slot_index = values.index(self.slot_var.get())
        self.workload_editor.bind_slot(self.get_current_slot())
        self._recalculate_summary()

    def _recalculate_summary(self) -> None:
        slot = self.get_current_slot()
        if slot is None:
            self.summary_var.set("Нет активного ИП.")
            return
        plan = calculate_plan(slot)
        lines = [
            f"Слот: {slot.display_name()}",
            f"Учебная нагрузка: {plan.section_totals.teaching} / {slot.teaching_limit} ч",
            f"Учебно-методическая: {plan.section_totals.methodical} ч",
            f"Организационно-методическая: {plan.section_totals.organizational} ч",
            f"Научная: {plan.section_totals.research} ч",
            f"Воспитательная: {plan.section_totals.educational} ч",
            f"Итого: {plan.section_totals.grand_total} / {plan.total_limit} ч",
        ]
        if plan.warnings:
            lines.append("")
            lines.extend(f"• {warning}" for warning in plan.warnings)
        self.summary_var.set("\n".join(lines))
