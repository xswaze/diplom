from __future__ import annotations

from decimal import Decimal

from data import get_norm_definition
from models import (
    DEFAULT_RECTOR_NORM,
    IndividualPlan,
    PlanSlot,
    SectionTotals,
    TeacherWorkload,
    WorkEntry,
    quantize_hours,
)


def split_teacher_load(teacher: TeacherWorkload, total_rate: Decimal | float | str) -> list[PlanSlot]:
    total_rate_decimal = Decimal(str(total_rate))
    if total_rate_decimal <= 0:
        total_rate_decimal = Decimal("1.0")

    slot_rates: list[Decimal] = []
    remaining = total_rate_decimal
    while remaining > 0:
        current = min(Decimal("1.0"), remaining)
        slot_rates.append(quantize_hours(current))
        remaining = quantize_hours(remaining - current)
        if remaining < Decimal("0.01"):
            remaining = Decimal("0")

    slots = [
        PlanSlot(
            slot_id=f"{teacher.teacher_name}::{index}",
            teacher_name=teacher.teacher_name,
            slot_index=index,
            slot_rate=slot_rate,
            position=teacher.position,
            academic_year=teacher.academic_year,
            department=teacher.inferred_department,
        )
        for index, slot_rate in enumerate(slot_rates)
    ]
    _distribute_teaching_rows(teacher, slots)
    return slots


def calculate_plan(slot: PlanSlot, rector_norm: Decimal = DEFAULT_RECTOR_NORM) -> IndividualPlan:
    section_totals = SectionTotals(teaching=slot.teaching_hours)
    warnings: list[str] = []

    for entry in slot.work_entries:
        definition = get_norm_definition(entry.norm_id)
        hours = _calculate_entry_hours(entry, definition, slot)
        entry.rate_per_unit = definition.get("rate_per_unit", Decimal("0"))
        entry.max_hours = definition.get("max_hours")
        entry.hours = hours

        if entry.section == "methodical":
            section_totals.methodical += hours
        elif entry.section == "organizational":
            section_totals.organizational += hours
        elif entry.section == "research":
            section_totals.research += hours
        elif entry.section == "educational":
            section_totals.educational += hours

    section_totals.teaching = quantize_hours(section_totals.teaching)
    section_totals.methodical = quantize_hours(section_totals.methodical)
    section_totals.organizational = quantize_hours(section_totals.organizational)
    section_totals.research = quantize_hours(section_totals.research)
    section_totals.educational = quantize_hours(section_totals.educational)

    teaching_limit = quantize_hours(Decimal("900") * slot.slot_rate)
    total_limit = quantize_hours(rector_norm * slot.slot_rate)
    if section_totals.teaching > teaching_limit:
        warnings.append(
            f"Учебная нагрузка {section_totals.teaching} ч превышает лимит {teaching_limit} ч для ставки {slot.slot_rate}."
        )
    if section_totals.grand_total > total_limit:
        warnings.append(
            f"Общая нагрузка {section_totals.grand_total} ч превышает норму {total_limit} ч для ставки {slot.slot_rate}."
        )

    return IndividualPlan(slot=slot, section_totals=section_totals, warnings=warnings)


def _distribute_teaching_rows(teacher: TeacherWorkload, slots: list[PlanSlot]) -> None:
    if not slots:
        return

    current_slot_index = 0
    current_remaining = slots[0].teaching_limit
    for row in teacher.rows:
        remaining_row_total = row.total
        while remaining_row_total > 0 and current_slot_index < len(slots):
            current_slot = slots[current_slot_index]
            take_hours = min(current_remaining, remaining_row_total)
            if take_hours > 0:
                current_slot.teaching_rows.append(
                    row.clone_with_total(take_hours, suffix=f"slot-{current_slot.slot_index + 1}")
                )
                remaining_row_total = quantize_hours(remaining_row_total - take_hours)
                current_remaining = quantize_hours(current_remaining - take_hours)
            if current_remaining <= 0:
                current_slot_index += 1
                if current_slot_index < len(slots):
                    current_remaining = slots[current_slot_index].teaching_limit


def _calculate_entry_hours(entry: WorkEntry, definition: dict, slot: PlanSlot) -> Decimal:
    quantity = quantize_hours(entry.quantity)
    if definition.get("uses_teaching_hours"):
        hours = quantize_hours(quantity * slot.teaching_hours)
    else:
        hours = quantize_hours(quantity * Decimal(str(definition.get("rate_per_unit", 0))))
    max_hours = definition.get("max_hours")
    if max_hours is not None:
        hours = min(hours, quantize_hours(max_hours))
    return quantize_hours(hours)

