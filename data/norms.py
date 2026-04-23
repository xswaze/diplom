from __future__ import annotations

from decimal import Decimal


SECTION_TITLES = {
    "methodical": "Раздел 2. Учебно-методическая работа",
    "organizational": "Раздел 3. Организационно-методическая работа",
    "research": "Раздел 4. Научно-исследовательская работа",
    "educational": "Раздел 5. Воспитательная работа",
}

DEFAULT_POSITIONS = [
    "ассистент",
    "преподаватель",
    "старший преподаватель",
    "доцент",
    "профессор",
    "зав. кафедрой",
]

WORK_NORMS = [
    {
        "id": "rpd_update",
        "section": "methodical",
        "title": "Корректировка РПД",
        "unit_label": "программ",
        "rate_per_unit": Decimal("20"),
    },
    {
        "id": "eor_create",
        "section": "methodical",
        "title": "Разработка ЭОР в Moodle",
        "unit_label": "дисциплин",
        "rate_per_unit": Decimal("50"),
        "max_hours": Decimal("50"),
    },
    {
        "id": "eor_support",
        "section": "methodical",
        "title": "Сопровождение ЭОР",
        "unit_label": "дисциплин",
        "rate_per_unit": Decimal("30"),
        "max_hours": Decimal("30"),
    },
    {
        "id": "new_course_prep",
        "section": "methodical",
        "title": "Подготовка к занятиям (новый курс)",
        "unit_label": "курсов",
        "rate_per_unit": Decimal("0"),
        "uses_teaching_hours": True,
    },
    {
        "id": "ongoing_course_prep",
        "section": "methodical",
        "title": "Подготовка к занятиям (читаемый курс)",
        "unit_label": "дисциплин",
        "rate_per_unit": Decimal("10"),
    },
    {
        "id": "new_lab_setup",
        "section": "methodical",
        "title": "Постановка новой лабораторной работы",
        "unit_label": "работ",
        "rate_per_unit": Decimal("17"),
    },
    {
        "id": "qualification",
        "section": "methodical",
        "title": "Повышение квалификации",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("100"),
    },
    {
        "id": "debt_consultations",
        "section": "methodical",
        "title": "Консультации по задолженностям",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("68"),
    },
    {
        "id": "weekly_consultations",
        "section": "methodical",
        "title": "Еженедельные консультации по дисциплинам",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("80"),
    },
    {
        "id": "department_meetings",
        "section": "organizational",
        "title": "Участие в заседаниях кафедры",
        "unit_label": "фактов",
        "rate_per_unit": Decimal("20"),
    },
    {
        "id": "academic_council_member",
        "section": "organizational",
        "title": "Участие в учёном совете (член)",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("10"),
    },
    {
        "id": "academic_council_secretary",
        "section": "organizational",
        "title": "Участие в учёном совете (учёный секретарь)",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("20"),
    },
    {
        "id": "head_of_department",
        "section": "organizational",
        "title": "Заведующий кафедрой",
        "unit_label": "фактов",
        "rate_per_unit": Decimal("300"),
    },
    {
        "id": "vice_head_umr",
        "section": "organizational",
        "title": "Зам. зав. по УМР",
        "unit_label": "фактов",
        "rate_per_unit": Decimal("300"),
    },
    {
        "id": "program_lead",
        "section": "organizational",
        "title": "Руководитель образовательной программы",
        "unit_label": "фактов",
        "rate_per_unit": Decimal("300"),
    },
    {
        "id": "career_guidance",
        "section": "organizational",
        "title": "Профориентационная работа",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("200"),
    },
    {
        "id": "scopus_article",
        "section": "research",
        "title": "Публикация статьи (Scopus/WoS)",
        "unit_label": "статей",
        "rate_per_unit": Decimal("30"),
    },
    {
        "id": "rinc_article",
        "section": "research",
        "title": "Публикация статьи (РИНЦ)",
        "unit_label": "статей",
        "rate_per_unit": Decimal("10"),
    },
    {
        "id": "conference_talk",
        "section": "research",
        "title": "Доклад на конференции",
        "unit_label": "докладов",
        "rate_per_unit": Decimal("10"),
    },
    {
        "id": "phd_supervision",
        "section": "research",
        "title": "Руководство аспирантами",
        "unit_label": "человек",
        "rate_per_unit": Decimal("50"),
    },
    {
        "id": "monograph",
        "section": "research",
        "title": "Подготовка монографии",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("300"),
    },
    {
        "id": "study_guide",
        "section": "research",
        "title": "Написание учебного пособия",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
        "max_hours": Decimal("300"),
    },
    {
        "id": "research_projects",
        "section": "research",
        "title": "Участие в НИР",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
    },
    {
        "id": "group_curator",
        "section": "educational",
        "title": "Кураторство группы",
        "unit_label": "групп",
        "rate_per_unit": Decimal("15"),
    },
    {
        "id": "educational_events",
        "section": "educational",
        "title": "Организация воспитательных мероприятий",
        "unit_label": "часов",
        "rate_per_unit": Decimal("1"),
    },
]

_NORMS_BY_ID = {item["id"]: item for item in WORK_NORMS}


def get_norm_definition(norm_id: str) -> dict:
    return _NORMS_BY_ID[norm_id]

