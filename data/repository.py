from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from logic.models import Allocation, Hall, Room, Student


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class AccommodationRepository:
    """Loads and saves accommodation data from the project CSV files.

    This class is the data layer. It does not decide whether a room is suitable
    or whether a student can be allocated. Its job is only to translate CSV rows
    into Python objects that the business logic layer can use.
    """

    def __init__(self, base_path: Path | str | None = None) -> None:
        # base_path is optional so tests can point the repository at a test
        # folder. The real app uses the project folder beside main.py.
        self.base_path = Path(base_path) if base_path else PROJECT_ROOT

    def _path(self, filename: str) -> Path:
        return self.base_path / filename

    def load_halls(self) -> list[Hall]:
        # halls.csv has a header row, so DictReader lets us use column names
        # like HallID and HallName instead of fragile numeric positions.
        with self._path("halls.csv").open(newline="", encoding="utf-8-sig") as file:
            return [
                Hall(
                    hall_id=int(row["HallID"]),
                    name=row["HallName"].strip(),
                    location=row["Location"].strip(),
                    capacity=int(row["Capacity"]),
                )
                for row in csv.DictReader(file)
            ]

    def load_rooms(self) -> list[Room]:
        # Room prices are converted to float because income calculations need
        # numbers, not text. GroundFloor is converted into a real True/False.
        with self._path("rooms.csv").open(newline="", encoding="utf-8-sig") as file:
            return [
                Room(
                    room_id=int(row["RoomID"]),
                    number=row["RoomNumber"].strip(),
                    room_type=row["RoomType"].strip(),
                    price_per_week=float(row["PricePerWeek"]),
                    hall_id=int(row["HallID"]),
                    ground_floor=row["GroundFloor"].strip().lower() == "true",
                )
                for row in csv.DictReader(file)
            ]

    def load_students(self) -> list[Student]:
        students: list[Student] = []
        with self._path("students.csv").open(newline="", encoding="utf-8-sig") as file:
            # students.csv does not include a header row in the uploaded data.
            # Because of that, this one file is read by position:
            # 0 ID, 1 name, 2 email, 3 phone, 4 year, 5 support, 6 course.
            reader = csv.reader(file)
            for row in reader:
                if not row or len(row) < 7:
                    continue
                students.append(
                    Student(
                        student_id=int(row[0]),
                        name=row[1].strip(),
                        email=row[2].strip(),
                        phone=row[3].strip(),
                        year=int(row[4]),
                        support_need=_clean_optional(row[5]),
                        course=row[6].strip(),
                    )
                )
        return students

    def load_tenancies(self) -> list[Allocation]:
        # A tenancy is the existing allocation record. If a room appears here,
        # the app treats that room as occupied.
        with self._path("tenancies.csv").open(newline="", encoding="utf-8-sig") as file:
            return [
                Allocation(
                    tenancy_id=int(row["TenancyID"]),
                    student_id=int(row["StudentID"]),
                    room_id=int(row["RoomID"]),
                    academic_year=row["AcademicYear"].strip(),
                )
                for row in csv.DictReader(file)
            ]

    def save_allocations(self, rows: Iterable[dict[str, object]], path: Path | str) -> Path:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        # The export includes human-readable names and hall details, not only
        # IDs, so staff can open the saved CSV without cross-checking files.
        fieldnames = [
            "TenancyID",
            "StudentID",
            "StudentName",
            "Email",
            "RoomID",
            "RoomNumber",
            "HallName",
            "Location",
            "RoomType",
            "PricePerWeek",
            "AcademicYear",
        ]
        with destination.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            for row in rows:
                writer.writerow({field: row.get(field, "") for field in fieldnames})
        return destination


def _clean_optional(value: str) -> str:
    # The uploaded data uses the text "None" for students without support needs.
    # Turning that into an empty string makes later checks easier to read.
    value = value.strip()
    return "" if value.lower() in {"", "none", "null", "n/a"} else value
