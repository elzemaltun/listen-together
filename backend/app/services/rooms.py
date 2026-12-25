"""Service layer: the rules for creating and joining rooms.

This file knows nothing about HTTP or about how rooms are stored.
"""

import secrets
import string
import time

from app.models import Playback, Room, VersionConflict
from app.storage.catalogue import get_tracks

CODE_ALPHABET = string.ascii_uppercase + string.digits
CODE_LENGTH = 6
ATTEMPTS = 5


class RoomNotFound(Exception):
    pass


class UsernameTaken(Exception):
    pass


class TrackNotFound(Exception):
    pass


class NoTracksInQueue(Exception):
    pass


class NotInRoom(Exception):
    pass

def retry_on_conflict(method):
        # custom decorator
        """Runs the method again if another backend tries to save the room at the same time"""
        def wrapper(*args, **kwargs):
            for attempt in range(ATTEMPTS):
                try:
                    return method(*args, **kwargs)
                except VersionConflict:
                    if attempt == ATTEMPTS - 1:
                        raise # give up after 5 tries
        return wrapper

class RoomService:
    def __init__(self, store) -> None:
        # store: any object with get(), save() and exists(), e.g. InMemoryRoomStore or MongoRoomStore
        self._store = store

    def create_room(self, username: str) -> Room:
        code = self._new_code()
        room = Room(code=code, host=username, participants=[username])
        self._store.save(room)
        return room

    @retry_on_conflict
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

    @retry_on_conflict
    def add_to_queue(self, code: str, track_id: str) -> Room:
        room = self.get_room(code)
        if not any(track.id == track_id for track in get_tracks()):
            raise TrackNotFound(track_id)
        room.queue.append(track_id)
        self._store.save(room)
        return room

    @retry_on_conflict
    def remove_from_queue(self, code: str, track_id: str) -> Room:
        room = self.get_room(code)
        if track_id not in room.queue:
            raise TrackNotFound(track_id)
        room.queue.remove(track_id)
        self._store.save(room)
        return room

    def _new_code(self) -> str:
        while True:
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
            if not self._store.exists(code):
                return code

    @retry_on_conflict
    def play(self, code: str) -> Room:
        room = self.get_room(code)
        if room.playback.track_id is None:
            self._start_next_track(room)
            if room.playback.track_id is None:
                # No tracks in queue
                raise NoTracksInQueue()
        room.playback.is_playing = True
        room.playback.updated_at = time.time()
        self._store.save(room)
        return room

    @retry_on_conflict
    def pause(self, code: str) -> Room:
        room = self.get_room(code)
        if room.playback.is_playing == True:
            room.playback.position += time.time() - room.playback.updated_at
            room.playback.is_playing = False
            room.playback.updated_at = time.time()
        self._store.save(room)
        return room

    @retry_on_conflict
    def skip(self, code: str) -> Room:
        room = self.get_room(code)
        self._start_next_track(room)
        self._store.save(room)
        return room

    @retry_on_conflict
    def vote_skip(self, code: str, username: str) -> Room:
        room = self.get_room(code)
        if username not in room.participants:
            raise NotInRoom(username)
        if username not in room.votes_to_skip:
            room.votes_to_skip.append(username)
        if len(room.votes_to_skip) >= (len(room.participants) // 2) + 1:
            self._start_next_track(room)
        self._store.save(room)
        return room

    @retry_on_conflict
    def track_ended(self, code: str, track_id: str, updated_at: float) -> Room:
        room = self.get_room(code)
        playback = room.playback
        # every tab reports when a song ends but we only need the first report
        # once we moved to the next track, track_id and updated_at changes
        if playback.is_playing and playback.track_id == track_id and playback.updated_at == updated_at:
            self._start_next_track(room)
            self._store.save(room)
        return room

    def _start_next_track(self, room: Room) -> None:
        room.votes_to_skip.clear()
        if not room.queue:
            room.playback = Playback()
            return
        room.playback.track_id = room.queue.pop(0)
        room.playback.position = 0.0
        room.playback.updated_at = time.time()