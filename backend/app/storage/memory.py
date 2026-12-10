"""Storage layer: keeps rooms in a Python dictionary.

Everything is lost when the server stops."""

from app.models import Room


class InMemoryRoomStore:
    def __init__(self) -> None:
        self._rooms: dict[str, Room] = {}

    def get(self, code: str) -> Room | None:
        return self._rooms.get(code)

    def save(self, room: Room) -> None:
        self._rooms[room.code] = room

    def exists(self, code: str) -> bool:
        return code in self._rooms
