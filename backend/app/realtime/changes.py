"""Realtime layer: listens to MongoDB and pushes every room change to this backend's tabs.

Every backend runs this listener, so a change made through ANY backend reaches EVERY tab.
"""

from pymongo import AsyncMongoClient

from app.api.rooms import room_message
from app.realtime.connections import ConnectionManager
from app.storage.mongo import to_room


async def push_room_changes(url: str, manager: ConnectionManager, database: str = "listen_together") -> None:
    rooms = AsyncMongoClient(url)[database]["rooms"]
    # A change stream: MongoDB sends us an event every time a room is saved
    async with await rooms.watch() as changes:
        async for change in changes:
            room = to_room(change["fullDocument"])
            print("change from MongoDB:", room.code, flush=True)
            await manager.broadcast(room.code, room_message(room))