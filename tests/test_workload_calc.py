from decimal import Decimal
import unittest

from core.workload_calc import calculate_plan, split_teacher_load
from models.domain import TeacherWorkload, WorkEntry, WorkloadRow, format_decimal


class WorkloadCalcTests(unittest.TestCase):
    def test_split_rate_into_multiple_slots(self):
        teacher = TeacherWorkload(
            teacher_name="Иванов И.И.",
            rows=[
                WorkloadRow(
                    teacher_name="Иванов И.И.",
                    discipline="Математика",
                    total=Decimal("1200"),
                )
            ],
        )

        slots = split_teacher_load(teacher, Decimal("1.5"))

        self.assertEqual([slot.slot_rate for slot in slots], [Decimal("1.00"), Decimal("0.50")])
        self.assertEqual(slots[0].teaching_hours, Decimal("900.00"))
        self.assertEqual(slots[1].teaching_hours, Decimal("300.00"))

    def test_calculate_plan_limits_each_slot_separately(self):
        teacher = TeacherWorkload(
            teacher_name="Петров П.П.",
            rows=[
                WorkloadRow(
                    teacher_name="Петров П.П.",
                    discipline="Физика",
                    total=Decimal("500"),
                )
            ],
        )

        slot = split_teacher_load(teacher, Decimal("0.5"))[0]
        slot.work_entries.append(
            WorkEntry(
                norm_id="qualification",
                section="methodical",
                title="Повышение квалификации",
                quantity=Decimal("120"),
            )
        )

        plan = calculate_plan(slot)

        self.assertEqual(plan.section_totals.methodical, Decimal("100.00"))
        self.assertEqual(plan.total_limit, Decimal("774.00"))
        self.assertFalse(plan.warnings)

    def test_format_decimal_normalizes_rate_output(self):
        self.assertEqual(format_decimal(Decimal("1.00")), "1.0")
        self.assertEqual(format_decimal(Decimal("0.50")), "0.5")
        self.assertEqual(format_decimal(Decimal("1.25")), "1.25")


if __name__ == "__main__":
    unittest.main()
