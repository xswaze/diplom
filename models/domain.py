from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from typing import Any


DEFAULT_RECTOR_NORM = Decimal("1548")
DEFAULT_ACADEMIC_LIMIT = Decimal("900")
HOURLY_FIELD_ORDER = [
    "lectures",
    "labs",
    "practices",
    "consultations",
    "course_projects",
    "course_works",
    "credits",
    "differential_credits",
    "exams",
    "total",
]


def quantize_hours(value: Decimal | int | float | str) -> Decimal:
    return Decimal(str(value or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def format_decimal(value: Decimal | int | float | str) -> str:
    normalized = quantize_hours(value).normalize()
    text = format(normalized, "f")
    if "." not in text:
        return f"{text}.0"
    text = text.rstrip("0").rstrip(".")
    if "." not in text:
        return f"{text}.0"
    return text


@dataclass(slots=True)
class WorkloadRow:
    teacher_name: str
    discipline: str
    semester: str = ""
    faculty: str = ""
    education_form: str = ""
    weeks: str = ""
    group_name: str = ""
    lectures: Decimal = Decimal("0")
    labs: Decimal = Decimal("0")
    practices: Decimal = Decimal("0")
    consultations: Decimal = Decimal("0")
    course_projects: Decimal = Decimal("0")
    course_works: Decimal = Decimal("0")
    credits: Decimal = Decimal("0")
    differential_credits: Decimal = Decimal("0")
    exams: Decimal = Decimal("0")
    total: Decimal = Decimal("0")
    source_row: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def clone_with_total(self, new_total: Decimal, suffix: str = "") -> "WorkloadRow":
        ratio = Decimal("0")
        if self.total > 0:
            ratio = (new_total / self.total).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

        cloned = WorkloadRow(
            teacher_name=self.teacher_name,
            discipline=self.discipline,
            semester=self.semester,
            faculty=self.faculty,
            education_form=self.education_form,
            weeks=self.weeks,
            group_name=self.group_name,
            source_row=self.source_row,
            metadata=dict(self.metadata),
        )
        for field_name in HOURLY_FIELD_ORDER:
            value = getattr(self, field_name)
            if field_name == "total":
                setattr(cloned, field_name, quantize_hours(new_total))
            elif self.total > 0:
                setattr(cloned, field_name, quantize_hours(value * ratio))
            else:
                setattr(cloned, field_name, quantize_hours(value))
        if suffix:
            cloned.metadata["slot_suffix"] = suffix
        return cloned


@dataclass(slots=True)
class TeacherWorkload:
    teacher_name: str
    rows: list[WorkloadRow] = field(default_factory=list)
    inferred_department: str = ""
    rate: Decimal = Decimal("1.0")
    position: str = "преподаватель"
    academic_year: str = ""
    summary_total_hours: Decimal = Decimal("0")
    short_name: str = ""

    @property
    def total_auditory_hours(self) -> Decimal:
        if self.summary_total_hours > 0:
            return quantize_hours(self.summary_total_hours)
        return quantize_hours(sum((row.total for row in self.rows), start=Decimal("0")))

    @property
    def disciplines_count(self) -> int:
        return len({row.discipline for row in self.rows if row.discipline})


@dataclass(slots=True)
class WorkEntry:
    norm_id: str
    section: str
    title: str
    quantity: Decimal = Decimal("1")
    rate_per_unit: Decimal = Decimal("0")
    hours: Decimal = Decimal("0")
    max_hours: Decimal | None = None
    notes: str = ""


@dataclass(slots=True)
class SectionTotals:
    teaching: Decimal = Decimal("0")
    methodical: Decimal = Decimal("0")
    organizational: Decimal = Decimal("0")
    research: Decimal = Decimal("0")
    educational: Decimal = Decimal("0")

    @property
    def extra_work(self) -> Decimal:
        return quantize_hours(self.methodical + self.organizational + self.research + self.educational)

    @property
    def grand_total(self) -> Decimal:
        return quantize_hours(self.teaching + self.extra_work)


@dataclass(slots=True)
class PlanSlot:
    slot_id: str
    teacher_name: str
    slot_index: int
    slot_rate: Decimal
    position: str = "преподаватель"
    academic_year: str = ""
    department: str = ""
    teaching_rows: list[WorkloadRow] = field(default_factory=list)
    work_entries: list[WorkEntry] = field(default_factory=list)

    @property
    def teaching_hours(self) -> Decimal:
        return quantize_hours(sum((row.total for row in self.teaching_rows), start=Decimal("0")))

    @property
    def teaching_limit(self) -> Decimal:
        return quantize_hours(DEFAULT_ACADEMIC_LIMIT * self.slot_rate)

    def display_name(self) -> str:
        return f"ИП {self.slot_index + 1} ({format_decimal(self.slot_rate)})"


@dataclass(slots=True)
class IndividualPlan:
    slot: PlanSlot
    section_totals: SectionTotals
    warnings: list[str] = field(default_factory=list)

    @property
    def total_limit(self) -> Decimal:
        return quantize_hours(DEFAULT_RECTOR_NORM * self.slot.slot_rate)


@dataclass(slots=True)
class TeacherProfile:
    workload: TeacherWorkload
    slots: list[PlanSlot] = field(default_factory=list)


@dataclass(slots=True)
class GenerationConfig:
    template_path: str
    output_dir: str
    rector_norm: Decimal = DEFAULT_RECTOR_NORM
