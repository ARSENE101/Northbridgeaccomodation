from __future__ import annotations

from data.repository import AccommodationRepository


def build_rooms_array() -> list[list[object]]:
    repository = AccommodationRepository()
    halls = {hall.hall_id: hall for hall in repository.load_halls()}
    occupied_room_ids = {allocation.room_id for allocation in repository.load_tenancies()}
    students = {student.student_id: student for student in repository.load_students()}
    room_to_student = {
        allocation.room_id: students.get(allocation.student_id)
        for allocation in repository.load_tenancies()
    }

    rooms: list[list[object]] = []
    for room in repository.load_rooms():
        student = room_to_student.get(room.room_id)
        occupant = student.name if student else "EMPTY"
        if room.room_id in occupied_room_ids and student is None:
            occupant = "ALLOCATED"
        rooms.append(
            [
                halls[room.hall_id].name,
                room.number,
                occupant,
                room.ground_floor,
                room.room_type,
                room.price_per_week,
            ]
        )
    return rooms


rooms = build_rooms_array()
