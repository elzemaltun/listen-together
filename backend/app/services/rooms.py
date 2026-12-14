"""Service layer: the rules for creating and joining rooms.

This file knows nothing about HTTP or about how rooms are stored.
"""

import secrets
import string

from app.models import Room
from app.storage.memory import InMemoryRoomStore
from app.storage.catalogue import get_tracks

CODE_ALPHABET = string.ascii_uppercase + string.digits
CODE_LENGTH = 6


class RoomNotFound(Exception):
    pass


class UsernameTaken(Exception):
    pass


class TrackNotFound(Exception):
    pass


class RoomService:
    def __init__(self, store: InMemoryRoomStore) -> None:
        self._store = store

    def create_room(self, username: str) -> Room:
        code = self._new_code()
        room = Room(code=code, host=username, participants=[username])
        self._store.save(room)
        return room

    def join_room(self, code: str, username: str) -> Room:
        room = self.get_room(code)
        if username in room.participants:
            raise UsernameTaken(username)
        room.participants.append(username)
        self._store.save(room)
        return room

    def get_room(self, code: str) -> Room:
        room = self._store.get(code.upper())
        if room is None:
            raise RoomNotFound(code)
        return room

    def add_to_queue(self, code: str, track_id: str) -> Room:
        room = self.get_room(code)
        if not any(track.id == track_id for track in get_tracks()):
            raise TrackNotFound(track_id)
        room.queue.append(track_id)
        self._store.save(room)
        return room

    def _new_code(self) -> str:
        while True:
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
            if not self._store.exists(code):
                return code

    def play(self, code: str) -> Room:
        room = self.get_room(code)
        room.playback.is_playing = True
        self._store.save(room)
        return room

    def pause(self, code: str) -> Room:
        room = self.get_room(code)
        room.playback.is_playing = False
        self._store.save(room)
        return room