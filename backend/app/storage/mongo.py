"""Storage layer: keeps rooms in MongoDB.

Rooms survive restarts, and several backend instances can share them.
Each room is one document in the "rooms" collection; the room code is its _id.
"""

from dataclasses import asdict

from pymongo import MongoClient

from app.models import Playback, Room, VersionConflict


class MongoRoomStore:
    def __init__(self, url: str, database: str = "listen_together") -> None:
        # Fail after 5 s instead of the default 30 s if MongoDB is not reachable
        self._client = MongoClient(url, serverSelectionTimeoutMS=5000)
        self._rooms = self._client[database]["rooms"]

    def get(self, code: str) -> Room | None:
        document = self._rooms.find_one({"_id": code})
        if document is None:
            return None
        return to_room(document)

    def save(self, room: Room) -> None:
        read_version = room.version
        room.version += 1
        if read_version == 0:
            self._rooms.insert_one(_to_document(room))
            return
        # replace the room only if it has the same version it read
        result = self._rooms.replace_one({"_id": room.code, "version": read_version}, _to_document(room))
        if result.matched_count == 0:
            raise VersionConflict(room.code)
        

    def exists(self, code: str) -> bool:
        return self._rooms.count_documents({"_id": code}, limit=1) > 0


def _to_document(room: Room) -> dict:
    document = asdict(room)  # dataclass -> dict, including the nested Playback
    document["_id"] = document.pop("code")
    return document


def to_room(document: dict) -> Room:
    return Room(
        code=document["_id"],
        host=document["host"],
        participants=document["participants"],
        queue=document["queue"],
        playback=Playback(**document["playback"]),
        votes_to_skip=document["votes_to_skip"],
        version=document["version"],
    )
