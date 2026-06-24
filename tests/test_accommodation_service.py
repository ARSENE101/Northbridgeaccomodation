from __future__ import annotations

import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from data.repository import AccommodationRepository
from logic.accommodation_service import AccommodationService
from logic.models import Student


class AccommodationServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.service = AccommodationService(AccommodationRepository(PROJECT_ROOT))

    def test_vacancies_exclude_allocated_rooms(self) -> None:
        allocated_room_ids = self.service.occupied_room_ids()
        vacancy_room_ids = {row["RoomID"] for row in self.service.vacancy_rows()}
        self.assertTrue(allocated_room_ids)
        self.assertFalse(allocated_room_ids.intersection(vacancy_room_ids))

    def test_wheelchair_student_only_gets_ground_floor_matches(self) -> None:
        student = Student(
            student_id=9001,
            name="Test Student",
            email="test@example.com",
            phone="",
            year=1,
            support_need="Wheelchair Access",
            course="Testing",
        )
        rows = self.service.find_suitable_rooms(student)
        self.assertTrue(rows)
        self.assertTrue(all(row["GroundFloor"] == "Yes" for row in rows))

    def test_allocate_room_adds_allocation_and_reset_restores_original(self) -> None:
        original_count = len(self.service.allocations)
        student = Student(
            student_id=9002,
            name="Allocation Test",
            email="allocation@example.com",
            phone="",
            year=1,
            support_need="",
            course="Testing",
        )
        room_id = int(self.service.vacancy_rows()[0]["RoomID"])
        self.service.allocate_room(student, room_id, "2025/26")
        self.assertEqual(len(self.service.allocations), original_count + 1)
        self.service.reset_allocations()
        self.assertEqual(len(self.service.allocations), original_count)

    def test_income_summary_uses_week_count(self) -> None:
        summary = self.service.income_summary(40)
        self.assertGreater(summary["weekly_total"], 0)
        self.assertEqual(summary["period_total"], summary["weekly_total"] * 40)


if __name__ == "__main__":
    unittest.main()
