"""Tests for the room rules, without any server or HTTP."""

import pytest
import time

from app.services.rooms import RoomNotFound, RoomService, TrackNotFound, UsernameTaken, NoTracksInQueue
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


def test_play_and_pause(service):
    room = service.create_room("elzem")
    service.add_to_queue(room.code, "2")
    service.play(room.code)
    assert room.playback.is_playing == True
    service.pause(room.code)
    assert room.playback.is_playing == False


def test_skip_to_next_track(service):
    room = service.create_room("elzem")
    service.add_to_queue(room.code, "2")
    service.add_to_queue(room.code, "3")
    service.play(room.code)
    assert room.playback.track_id == "2"
    service.skip(room.code)
    assert room.playback.track_id == "3"


def test_play_with_no_tracks_in_queue_fails(service):
    room = service.create_room("elzem")
    with pytest.raises(NoTracksInQueue):
        service.play(room.code)

def test_resume_continues_from_paused_position(service, monkeypatch):
    now = [1000.0]  # the fake clock
    monkeypatch.setattr(time, "time", lambda: now[0]) # time.time() now returns now[0]

    room = service.create_room("elzem")
    service.add_to_queue(room.code, "2")
    service.play(room.code) #t = 1000.0
    now[0] = 1010.0; service.pause(room.code) #t = 1010.0
    assert room.playback.position == 10.0 #10 seconds played
    now[0] = 1060.0; service.play(room.code) #50 seconds later, resume
    assert room.playback.position == 10.0 #position should still be 10 seconds
    assert room.playback.updated_at == 1060.0
    now[0] = 1075.0; service.pause(room.code) #15 seconds later, pause
    assert room.playback.position == 25.0 #position should now be 25 seconds

def test_track_ended(service):
    room = service.create_room("elzem")
    service.add_to_queue(room.code, "2")
    service.add_to_queue(room.code, "1")
    room = service.play(room.code)
    room = service.track_ended(room.code, "2", room.playback.updated_at)
    assert room.playback.track_id == "1"

def test_last_track_ending_stops_playback(service):
    room = service.create_room("elzem")
    service.add_to_queue(room.code, "1")
    room = service.play(room.code)
    room = service.track_ended(room.code, "1", room.playback.updated_at)
    assert room.playback.track_id is None
    assert room.playback.is_playing is False

def test_track_ended_reported_by_every_tab_moves_only_once(service):
    room = service.create_room("elzem")
    for track_id in ["1", "2", "3"]:
        service.add_to_queue(room.code, track_id)
    room = service.play(room.code)
    seen = room.playback.updated_at                 # the snapshot every tab saw
    service.track_ended(room.code, "1", seen)       # tab 1
    room = service.track_ended(room.code, "1", seen)  # tab 2: duplicate
    assert room.playback.track_id == "2"
    assert room.queue == ["3"]                      # only one song was used up
