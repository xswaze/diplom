from __future__ import annotations

from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from openpyxl import load_workbook

from models import TeacherWorkload, WorkloadRow, quantize_hours


def parse_workbook(path: str | Path) -> list[TeacherWorkload]:
    workbook = load_workbook(path, data_only=True)
    summary_entries = _parse_summary_sheet(workbook["Сводка"])

    grouped_rows: dict[str, list[WorkloadRow]] = defaultdict(list)
    for sheet_name in ("Осень", "Весна"):
        worksheet = workbook[sheet_name]
        for row in _parse_semester_sheet(worksheet, sheet_name):
            grouped_rows[row.teacher_name].append(row)

    result: list[TeacherWorkload] = []
    for short_name, summary in sorted(summary_entries.items(), key=lambda item: item[1]["full_name"]):
        rows = grouped_rows.get(short_name, [])
        result.append(
            TeacherWorkload(
                teacher_name=summary["full_name"],
                rows=_scale_rows_to_total(rows, summary["year_total"]),
                inferred_department=_first_non_empty(row.faculty for row in rows),
                rate=summary["rate"],
                position=summary["position"],
                summary_total_hours=summary["year_total"],
                short_name=short_name,
            )
        )
    return result


def _parse_summary_sheet(worksheet) -> dict[str, dict]:
    result: dict[str, dict] = {}
    for row_index in range(2, worksheet.max_row + 1):
        full_name = _stringify(worksheet.cell(row_index, 1).value)
        position = _stringify(worksheet.cell(row_index, 3).value)
        rate = _decimalize(worksheet.cell(row_index, 6).value)
        short_name = _stringify(worksheet.cell(row_index, 9).value)
        year_total = _decimalize(worksheet.cell(row_index, 22).value)
        if not full_name or not short_name:
            continue
        result[short_name] = {
            "full_name": full_name,
            "position": position or "преподаватель",
            "rate": rate if rate > 0 else Decimal("1.0"),
            "year_total": year_total,
        }
    if not result:
        raise ValueError("Не удалось прочитать лист 'Сводка'.")
    return result


def _parse_semester_sheet(worksheet, sheet_name: str) -> list[WorkloadRow]:
    rows: list[WorkloadRow] = []
    for row_index in range(3, worksheet.max_row + 1):
        teacher_short = _stringify(worksheet.cell(row_index, 30).value) or _stringify(worksheet.cell(row_index, 31).value)
        discipline = _stringify(worksheet.cell(row_index, 5).value)
        total = _decimalize(worksheet.cell(row_index, 28).value)
        if not teacher_short or not discipline or total <= 0:
            continue

        rows.append(
            WorkloadRow(
                teacher_name=teacher_short,
                discipline=discipline,
                semester=_stringify(worksheet.cell(row_index, 3).value) or sheet_name,
                faculty=_stringify(worksheet.cell(row_index, 1).value),
                education_form=_stringify(worksheet.cell(row_index, 2).value),
                weeks=_stringify(worksheet.cell(row_index, 4).value),
                group_name=_stringify(worksheet.cell(row_index, 29).value),
                lectures=_decimalize(worksheet.cell(row_index, 20).value),
                labs=_decimalize(worksheet.cell(row_index, 21).value),
                practices=_decimalize(worksheet.cell(row_index, 22).value),
                consultations=_decimalize(worksheet.cell(row_index, 23).value),
                course_projects=_decimalize(worksheet.cell(row_index, 24).value),
                course_works=Decimal("0"),
                credits=_decimalize(worksheet.cell(row_index, 25).value),
                differential_credits=Decimal("0"),
                exams=_decimalize(worksheet.cell(row_index, 26).value),
                total=total,
                source_row=row_index,
                metadata={"sheet": sheet_name, "teacher_short": teacher_short},
            )
        )
    return rows


def _stringify(value: object) -> str:
    return str(value or "").strip()


def _decimalize(value: object) -> Decimal:
    if value in (None, ""):
        return Decimal("0")
    if isinstance(value, Decimal):
        return quantize_hours(value)
    raw = str(value).strip().replace(",", ".")
    try:
        return quantize_hours(Decimal(raw))
    except Exception:
        return Decimal("0")


def _first_non_empty(values) -> str:
    for value in values:
        if value:
            return value
    return ""


def _scale_rows_to_total(rows: list[WorkloadRow], target_total: Decimal) -> list[WorkloadRow]:
    if not rows or target_total <= 0:
        return rows

    current_total = quantize_hours(sum((row.total for row in rows), start=Decimal("0")))
    if current_total <= 0 or current_total == target_total:
        return rows

    scaled_rows: list[WorkloadRow] = []
    accumulated = Decimal("0")
    for index, row in enumerate(rows):
        if index == len(rows) - 1:
            new_total = quantize_hours(target_total - accumulated)
        else:
            new_total = quantize_hours((row.total / current_total) * target_total)
            accumulated += new_total
        scaled_rows.append(row.clone_with_total(new_total))
    return scaled_rows
