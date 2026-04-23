from __future__ import annotations

from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

from data import SECTION_TITLES
from models import GenerationConfig, IndividualPlan, format_decimal


def generate_all_documents(plans: Iterable[IndividualPlan], config: GenerationConfig) -> list[Path]:
    output_paths: list[Path] = []
    for plan in plans:
        output_path = Path(config.output_dir) / _build_filename(plan)
        generate_doc(plan, config.template_path, output_path)
        output_paths.append(output_path)
    return output_paths


def generate_doc(plan: IndividualPlan, template_path: str, output_path: str | Path) -> None:
    document = Document(template_path)
    _clear_document(document)
    _build_document(document, plan)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    document.save(str(output_path))


def _clear_document(document: Document) -> None:
    body = document._element.body
    for child in list(body):
        if child.tag.endswith("sectPr"):
            continue
        body.remove(child)


def _build_document(document: Document, plan: IndividualPlan) -> None:
    slot = plan.slot

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("Индивидуальный план преподавателя").bold = True

    info = [
        f"Преподаватель: {slot.teacher_name}",
        f"Должность: {slot.position}",
        f"Кафедра: {slot.department or '-'}",
        f"Учебный год: {slot.academic_year or '-'}",
        f"Ставка ИП: {format_decimal(slot.slot_rate)}",
    ]
    for line in info:
        document.add_paragraph(line)

    document.add_paragraph("Таблица 1. Учебная работа")
    teaching_table = document.add_table(rows=1, cols=8)
    headers = ["Дисциплина", "Семестр", "Л", "ЛР", "ПЗ", "Конс", "Контроль", "Итого"]
    for index, label in enumerate(headers):
        teaching_table.rows[0].cells[index].text = label

    for row in slot.teaching_rows:
        cells = teaching_table.add_row().cells
        cells[0].text = row.discipline
        cells[1].text = row.semester
        cells[2].text = str(row.lectures)
        cells[3].text = str(row.labs)
        cells[4].text = str(row.practices)
        cells[5].text = str(row.consultations)
        control_total = row.course_projects + row.course_works + row.credits + row.differential_credits + row.exams
        cells[6].text = str(control_total)
        cells[7].text = str(row.total)

    document.add_paragraph("Таблица 2. Нагрузка 2-й половины дня")
    section_table = document.add_table(rows=1, cols=4)
    for index, label in enumerate(["Раздел", "Вид работы", "Кол-во", "Часы"]):
        section_table.rows[0].cells[index].text = label

    for entry in slot.work_entries:
        cells = section_table.add_row().cells
        cells[0].text = SECTION_TITLES.get(entry.section, entry.section)
        cells[1].text = entry.title
        cells[2].text = str(entry.quantity)
        cells[3].text = str(entry.hours)

    totals = plan.section_totals
    summary_lines = [
        f"Учебная работа: {totals.teaching} ч",
        f"Учебно-методическая работа: {totals.methodical} ч",
        f"Организационно-методическая работа: {totals.organizational} ч",
        f"Научно-исследовательская работа: {totals.research} ч",
        f"Воспитательная работа: {totals.educational} ч",
        f"Итого: {totals.grand_total} ч",
    ]
    document.add_paragraph()
    for line in summary_lines:
        document.add_paragraph(line)

    if plan.warnings:
        document.add_paragraph("Предупреждения:")
        for warning in plan.warnings:
            document.add_paragraph(warning, style="List Bullet")


def _build_filename(plan: IndividualPlan) -> str:
    surname = (plan.slot.teacher_name.split() or ["teacher"])[0]
    year = plan.slot.academic_year or "без-года"
    rate = format_decimal(plan.slot.slot_rate)
    return f"ИП_{surname}_{year}_{rate}.docx"
