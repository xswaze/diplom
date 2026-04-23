from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from core import calculate_plan, generate_all_documents, parse_workbook, split_teacher_load
from models import GenerationConfig, TeacherProfile

from .teacher_panel import TeacherPanel


class MainWindow:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Генератор ИП преподавателей")
        self.root.geometry("1400x900")

        self.template_path = str(Path.cwd() / "primer IP.docx")
        self.teacher_profiles: list[TeacherProfile] = []

        toolbar = ttk.Frame(root, padding=12)
        ttk.Button(toolbar, text="Загрузить расчёт нагрузки", command=self.load_workbook).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(toolbar, text="Выгрузить выбранный ИП", command=self.generate_selected_plan).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(toolbar, text="Выгрузить ИП преподавателя", command=self.generate_selected_teacher_documents).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(toolbar, text="Сгенерировать все ИП", command=self.generate_documents).pack(side=tk.LEFT)
        toolbar.pack(fill=tk.X)

        container = ttk.Panedwindow(root, orient=tk.HORIZONTAL)
        container.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        left = ttk.Frame(container, padding=(0, 0, 8, 0))
        container.add(left, weight=1)
        right = ttk.Frame(container)
        container.add(right, weight=2)

        ttk.Label(left, text="Найденные преподаватели").pack(anchor="w", pady=(0, 8))
        self.teacher_tree = ttk.Treeview(left, columns=("teacher", "hours", "rows"), show="headings")
        self.teacher_tree.heading("teacher", text="Преподаватель")
        self.teacher_tree.heading("hours", text="Аудиторные часы")
        self.teacher_tree.heading("rows", text="Строк")
        self.teacher_tree.column("teacher", width=280)
        self.teacher_tree.column("hours", width=140)
        self.teacher_tree.column("rows", width=60)
        self.teacher_tree.bind("<<TreeviewSelect>>", self.on_teacher_selected)
        self.teacher_tree.pack(fill=tk.BOTH, expand=True)

        self.teacher_panel = TeacherPanel(right)
        self.teacher_panel.pack(fill=tk.BOTH, expand=True)

        self.status_var = tk.StringVar(value="Загрузите Excel-файл с расчётом нагрузки.")
        ttk.Label(root, textvariable=self.status_var, padding=(12, 0, 12, 12)).pack(anchor="w")

    def load_workbook(self) -> None:
        path = filedialog.askopenfilename(
            title="Выберите Excel-файл",
            filetypes=[("Excel files", "*.xlsx *.xlsm"), ("All files", "*.*")],
        )
        if not path:
            return
        try:
            workloads = parse_workbook(path)
        except Exception as exc:
            messagebox.showerror("Ошибка загрузки", str(exc))
            return

        self.teacher_profiles = []
        for item in workloads:
            profile = TeacherProfile(workload=item)
            profile.slots = split_teacher_load(profile.workload, profile.workload.rate)
            self.teacher_profiles.append(profile)
        self._refresh_teacher_list()
        self.status_var.set(f"Загружено преподавателей: {len(self.teacher_profiles)}")

    def on_teacher_selected(self, _event=None) -> None:
        selection = self.teacher_tree.selection()
        if not selection:
            return
        current_profile = self.teacher_panel.profile
        if current_profile is not None:
            self.teacher_panel.save_current_settings()
        profile = self.teacher_profiles[int(selection[0])]
        self.teacher_panel.bind_profile(profile)

    def generate_documents(self) -> None:
        if not self.teacher_profiles:
            messagebox.showinfo("Нет данных", "Сначала загрузите Excel-файл.")
            return
        self.teacher_panel.save_current_settings()
        output_dir = filedialog.askdirectory(title="Выберите папку для сохранения ИП")
        if not output_dir:
            return

        plans = []
        for profile in self.teacher_profiles:
            if not profile.slots:
                profile.slots = split_teacher_load(profile.workload, profile.workload.rate)
            for slot in profile.slots:
                plans.append(calculate_plan(slot))

        try:
            generated = generate_all_documents(
                plans,
                GenerationConfig(template_path=self.template_path, output_dir=output_dir),
            )
        except Exception as exc:
            messagebox.showerror("Ошибка генерации", str(exc))
            return

        self.status_var.set(f"Сгенерировано документов: {len(generated)}")
        messagebox.showinfo("Готово", f"Создано файлов: {len(generated)}")

    def generate_selected_teacher_documents(self) -> None:
        profile = self._get_selected_profile()
        if profile is None:
            messagebox.showinfo("Нет выбора", "Сначала выберите преподавателя.")
            return
        self.teacher_panel.save_current_settings()
        output_dir = filedialog.askdirectory(title="Выберите папку для сохранения ИП преподавателя")
        if not output_dir:
            return
        plans = [calculate_plan(slot) for slot in profile.slots]
        generated = generate_all_documents(
            plans,
            GenerationConfig(template_path=self.template_path, output_dir=output_dir),
        )
        self.status_var.set(f"Сгенерировано документов для {profile.workload.teacher_name}: {len(generated)}")
        messagebox.showinfo("Готово", f"Создано файлов: {len(generated)}")

    def generate_selected_plan(self) -> None:
        profile = self._get_selected_profile()
        slot = self.teacher_panel.get_current_slot()
        if profile is None or slot is None:
            messagebox.showinfo("Нет выбора", "Сначала выберите преподавателя и ИП.")
            return
        self.teacher_panel.save_current_settings()
        slot = self.teacher_panel.get_current_slot()
        if slot is None:
            return
        output_dir = filedialog.askdirectory(title="Выберите папку для сохранения выбранного ИП")
        if not output_dir:
            return
        generated = generate_all_documents(
            [calculate_plan(slot)],
            GenerationConfig(template_path=self.template_path, output_dir=output_dir),
        )
        self.status_var.set(f"Сгенерирован выбранный ИП для {profile.workload.teacher_name}")
        messagebox.showinfo("Готово", f"Создан файл: {generated[0].name}")

    def _refresh_teacher_list(self) -> None:
        for item in self.teacher_tree.get_children():
            self.teacher_tree.delete(item)
        for index, profile in enumerate(self.teacher_profiles):
            self.teacher_tree.insert(
                "",
                tk.END,
                iid=str(index),
                values=(profile.workload.teacher_name, str(profile.workload.total_auditory_hours), len(profile.workload.rows)),
            )
        self.teacher_tree.configure(displaycolumns=("teacher", "hours", "rows"))
        if self.teacher_profiles:
            self.teacher_tree.selection_set("0")
            self.on_teacher_selected()

    def _get_selected_profile(self) -> TeacherProfile | None:
        selection = self.teacher_tree.selection()
        if not selection:
            return None
        return self.teacher_profiles[int(selection[0])]
