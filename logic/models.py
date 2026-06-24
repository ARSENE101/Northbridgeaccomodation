from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Hall:
    # A hall is a building or accommodation block. The room data stores HallID,
    # so this object gives that ID a readable name, location, and capacity.
    hall_id: int
    name: str
    location: str
    capacity: int


@dataclass(frozen=True)
class Room:
    # Room stores the facts needed for searching and income calculations.
    # ground_floor is important because some support needs require access.
    room_id: int
    number: str
    room_type: str
    price_per_week: float
    hall_id: int
    ground_floor: bool


@dataclass(frozen=True)
class Student:
    # Student is kept separate from Allocation because a person can exist in
    # the student file even if they do not currently have a room.
    student_id: int
    name: str
    email: str
    phone: str
    year: int
    support_need: str
    course: str


@dataclass(frozen=True)
class Allocation:
    # Allocation links one student to one room for an academic year. This is
    # based on the tenancies.csv file and any new allocations made in the app.
    tenancy_id: int
    student_id: int
    room_id: int
    academic_year: str
