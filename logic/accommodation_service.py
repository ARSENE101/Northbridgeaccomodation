from __future__ import annotations

from dataclasses import replace

from data.repository import AccommodationRepository
from logic.models import Allocation, Hall, Room, Student


class AccommodationService:
    """Business rules for room search, allocation, vacancies, and income.

    This is the business logic layer. The UI asks this class questions such as
    "which rooms are vacant?" and "can this student be allocated here?" Keeping
    the rules here prevents the PyQt screen code from becoming tangled with the
    actual accommodation decisions.
    """

    def __init__(self, repository: AccommodationRepository) -> None:
        self.repository = repository
        self.reload()

    def reload(self) -> None:
        # Dictionaries make lookups fast and clear. For example, when an
        # allocation references RoomID 25, self.rooms[25] gives us the room.
        self.halls: dict[int, Hall] = {hall.hall_id: hall for hall in self.repository.load_halls()}
        self.rooms: dict[int, Room] = {room.room_id: room for room in self.repository.load_rooms()}
        self.students: dict[int, Student] = {
            student.student_id: student for student in self.repository.load_students()
        }
        # These originals are kept so "Reset Session" can undo allocations
        # made during the current run without rewriting the uploaded CSV files.
        self._original_student_ids = set(self.students)
        self._original_allocations = self.repository.load_tenancies()
        self.allocations = list(self._original_allocations)

    def reset_allocations(self) -> None:
        # Reset means "go back to the tenancy file as it was loaded", not
        # "delete the CSV". That makes it safe for office staff to experiment.
        self.allocations = list(self._original_allocations)
        for student_id in list(self.students):
            if student_id not in self._original_student_ids:
                del self.students[student_id]

    def halls_for_combo(self) -> list[Hall]:
        return sorted(self.halls.values(), key=lambda hall: hall.name)

    def room_types(self) -> list[str]:
        return sorted({room.room_type for room in self.rooms.values()})

    def existing_students(self) -> list[Student]:
        return sorted(self.students.values(), key=lambda student: (student.name, student.student_id))

    def get_student(self, student_id: int) -> Student | None:
        return self.students.get(student_id)

    def upsert_student(self, student: Student) -> Student:
        # "Upsert" means update if the student already exists, otherwise insert.
        # This is useful because staff may correct a typo before allocating.
        current = self.students.get(student.student_id)
        if current is None:
            self.students[student.student_id] = student
            return student
        updated = replace(
            current,
            name=student.name,
            email=student.email,
            phone=student.phone,
            year=student.year,
            support_need=student.support_need,
            course=student.course,
        )
        self.students[student.student_id] = updated
        return updated

    def occupied_room_ids(self) -> set[int]:
        return {allocation.room_id for allocation in self.allocations}

    def allocated_student_ids(self) -> set[int]:
        return {allocation.student_id for allocation in self.allocations}

    def available_rooms(self) -> list[Room]:
        # A room is available when its RoomID is not present in the tenancy list
        # or in any new allocations made during this app session.
        occupied = self.occupied_room_ids()
        return [room for room in self.rooms.values() if room.room_id not in occupied]

    def find_suitable_rooms(
        self,
        student: Student,
        hall_id: int | None = None,
        room_type: str | None = None,
        max_budget: float | None = None,
        ground_floor_required: bool = False,
    ) -> list[dict[str, object]]:
        # The UI gives us optional filters. None means "do not filter by that
        # field"; for example, hall_id=None means any hall is acceptable.
        matches = [
            room
            for room in self.available_rooms()
            if self._room_matches(
                room,
                student,
                hall_id=hall_id,
                room_type=room_type,
                max_budget=max_budget,
                ground_floor_required=ground_floor_required,
            )
        ]
        # Cheapest suitable rooms are shown first because price is a practical
        # decision point for students and office staff.
        matches.sort(key=lambda room: (room.price_per_week, self.halls[room.hall_id].name, room.number))
        return [self.room_to_row(room) for room in matches]

    def allocate_room(self, student: Student, room_id: int, academic_year: str) -> Allocation:
        # These checks protect the data from impossible allocations. They are
        # repeated here even though the UI tries to guide the user, because the
        # business layer should remain correct on its own.
        if not academic_year.strip():
            raise ValueError("Academic year is required.")
        if room_id not in self.rooms:
            raise ValueError("Selected room does not exist.")
        room = self.rooms[room_id]
        if room_id in self.occupied_room_ids():
            raise ValueError("Selected room is already allocated.")
        if student.student_id in self.allocated_student_ids():
            raise ValueError("This student already has an allocation.")
        if self._needs_ground_floor(student, False) and not room.ground_floor:
            raise ValueError("This student's support need requires a ground-floor room.")

        self.upsert_student(student)
        # New tenancy IDs continue from the largest existing ID, which keeps
        # exported allocation records unique and easy to trace.
        next_id = max((allocation.tenancy_id for allocation in self.allocations), default=0) + 1
        allocation = Allocation(
            tenancy_id=next_id,
            student_id=student.student_id,
            room_id=room_id,
            academic_year=academic_year.strip(),
        )
        self.allocations.append(allocation)
        return allocation

    def allocation_rows(self) -> list[dict[str, object]]:
        rows = [self.allocation_to_row(allocation) for allocation in self.allocations]
        rows.sort(key=lambda row: (str(row["AcademicYear"]), str(row["HallName"]), str(row["RoomNumber"])))
        return rows

    def vacancy_rows(
        self,
        hall_id: int | None = None,
        room_type: str | None = None,
        max_budget: float | None = None,
        ground_floor_only: bool = False,
    ) -> list[dict[str, object]]:
        rooms = [
            room
            for room in self.available_rooms()
            if (hall_id is None or room.hall_id == hall_id)
            and (room_type is None or room.room_type == room_type)
            and (max_budget is None or room.price_per_week <= max_budget)
            and (not ground_floor_only or room.ground_floor)
        ]
        rooms.sort(key=lambda room: (self.halls[room.hall_id].name, room.room_type, room.price_per_week))
        return [self.room_to_row(room) for room in rooms]

    def income_summary(self, weeks: int) -> dict[str, object]:
        # Income is based on allocated rooms only. Vacant rooms are excluded
        # because they are not currently producing accommodation income.
        allocation_rows = self.allocation_rows()
        weekly_total = sum(float(row["PricePerWeek"]) for row in allocation_rows)
        by_hall: dict[str, float] = {}
        for row in allocation_rows:
            by_hall[str(row["HallName"])] = by_hall.get(str(row["HallName"]), 0.0) + float(row["PricePerWeek"])
        return {
            "allocated_rooms": len(allocation_rows),
            "weekly_total": weekly_total,
            "period_total": weekly_total * weeks,
            "weeks": weeks,
            "by_hall": dict(sorted(by_hall.items())),
        }

    def save_allocations(self, path: str) -> None:
        self.repository.save_allocations(self.allocation_rows(), path)

    def room_to_row(self, room: Room) -> dict[str, object]:
        # Tables in PyQt are easiest to fill from plain dictionaries. This
        # method converts a Room object into the display-friendly values.
        hall = self.halls[room.hall_id]
        return {
            "RoomID": room.room_id,
            "RoomNumber": room.number,
            "HallName": hall.name,
            "Location": hall.location,
            "RoomType": room.room_type,
            "PricePerWeek": f"{room.price_per_week:.2f}",
            "GroundFloor": "Yes" if room.ground_floor else "No",
        }

    def allocation_to_row(self, allocation: Allocation) -> dict[str, object]:
        student = self.students.get(allocation.student_id)
        room = self.rooms[allocation.room_id]
        room_row = self.room_to_row(room)
        return {
            "TenancyID": allocation.tenancy_id,
            "StudentID": allocation.student_id,
            "StudentName": student.name if student else "Unknown",
            "Email": student.email if student else "",
            "RoomID": allocation.room_id,
            "RoomNumber": room_row["RoomNumber"],
            "HallName": room_row["HallName"],
            "Location": room_row["Location"],
            "RoomType": room_row["RoomType"],
            "PricePerWeek": room_row["PricePerWeek"],
            "AcademicYear": allocation.academic_year,
        }

    def _room_matches(
        self,
        room: Room,
        student: Student,
        hall_id: int | None,
        room_type: str | None,
        max_budget: float | None,
        ground_floor_required: bool,
    ) -> bool:
        # Each False return explains one reason a room should be excluded from
        # the search results. Passing every check means the room is suitable.
        if hall_id is not None and room.hall_id != hall_id:
            return False
        if room_type is not None and room.room_type != room_type:
            return False
        if max_budget is not None and room.price_per_week > max_budget:
            return False
        if self._needs_ground_floor(student, ground_floor_required) and not room.ground_floor:
            return False
        return True

    @staticmethod
    def _needs_ground_floor(student: Student, ground_floor_required: bool) -> bool:
        # Wheelchair and mobility needs automatically require a ground-floor
        # room, even if the checkbox was not manually selected.
        if ground_floor_required:
            return True
        support = student.support_need.lower()
        return "wheelchair" in support or "mobility" in support
