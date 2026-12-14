"""Tests for the room rules, without any server or HTTP."""

import pytest

from app.services.rooms import RoomNotFound, RoomService, TrackNotFound, UsernameTaken
from app.storage.memory import InMemoryRoomStore


@pytest.fixture
def service() -> RoomService:
    return RoomService(InMemoryRoomStore())


def test_create_room_makes_creator_host_and_participant(service):
    room = service.create_room("elzem")
    assert room.host == "elzem"
    assert room.participants == ["elzem"]
    assert len(room.code) == 6


def test_room_codes_are_unique(service):
    codes = {service.create_room(f"user{i}").code for i in range(100)}
    assert len(codes) == 100


def test_join_adds_participant(service):
    room = service.create_room("elzem")
    joined = service.join_room(room.code, "marco")
    assert joined.participants == ["elzem", "marco"]


def test_join_is_case_insensitive_on_code(service):
    room = service.create_room("elzem")
    joined = service.join_room(room.code.lower(), "marco")
    assert joined.code == room.code


def test_join_unknown_room_fails(service):
    with pytest.raises(RoomNotFound):
        service.join_room("NOPE00", "marco")


def test_join_with_taken_username_fails(service):
    room = service.create_room("elzem")
    with pytest.raises(UsernameTaken):
        service.join_room(room.code, "elzem")

def test_add_to_queue_adds_track(service):
    room = service.create_room("elzem")
    updated = service.add_to_queue(room.code, "2")
    updated = service.add_to_queue(room.code, "3")
    assert updated.queue == ["2", "3"]

def test_add_non_existent_track_fails(service):
    room = service.create_room("elzem")
    with pytest.raises(TrackNotFound):
        service.add_to_queue(room.code, "999")
    assert room.queue == []
