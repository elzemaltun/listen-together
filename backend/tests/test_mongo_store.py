"""Tests for the MongoDB store. Needs MongoDB running: docker compose up -d mongo

If MongoDB is not reachable, these tests are skipped (not failed).
"""

import os
import asyncio

import pytest
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from app.models import Playback, Room
from app.services.rooms import RoomService
from app.storage.mongo import MongoRoomStore
from app.realtime.changes import push_room_changes

MONGO_URL = os.environ.get("TEST_MONGO_URL", "mongodb://localhost:27017/?directConnection=true")
TEST_DB = "listen_together_test"  # a separate database, so tests never touch real rooms

class FakeManager:
    # stands for ConnectionManager, remembers what would have been sent to the tabs
    def __init__(self):
        self.sent = []

    async def broadcast(self, code, message):
        self.sent.append((code, message))

@pytest.fixture
def store():
    client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=1000)
    try:
        client.admin.command("ping")
    except PyMongoError:
        pytest.skip("MongoDB is not running")
    client.drop_database(TEST_DB)  # start empty
    yield MongoRoomStore(MONGO_URL, database=TEST_DB)
    client.drop_database(TEST_DB)
    client.close()


def test_saved_room_comes_back_the_same(store):
    room = Room(
        code="ABC123",
        host="elzem",
        participants=["elzem", "marco"],
        queue=["2", "3"],
        playback=Playback(track_id="1", is_playing=True, position=12.5, updated_at=1734567890.123456),
        votes_to_skip=["marco"],
    )
    store.save(room)
    assert store.get("ABC123") == room


def test_unknown_room_is_none(store):
    assert store.get("NOPE00") is None
    assert store.exists("NOPE00") is False


def test_saving_again_replaces_the_room(store):
    store.save(Room(code="ABC123", host="elzem"))
    store.save(Room(code="ABC123", host="elzem", queue=["1"]))
    assert store.get("ABC123").queue == ["1"]
    assert store.exists("ABC123") is True


def test_two_backends_share_the_same_rooms(store):
    # Two services with their own store objects = two backend instances (or a restart)
    backend_a = RoomService(store)
    backend_b = RoomService(MongoRoomStore(MONGO_URL, database=TEST_DB))

    room = backend_a.create_room("elzem")
    backend_b.join_room(room.code, "marco")

    assert backend_a.get_room(room.code).participants == ["elzem", "marco"]

@pytest.mark.anyio #for pytest to run async function
async def test_two_backends_receive_updates(store):
    manager = FakeManager()
    listener = asyncio.create_task(push_room_changes(MONGO_URL, manager, database=TEST_DB))
    await asyncio.sleep(0.5)                       # let the listener start watching

    store.save(Room(code="ABC123", host="elzem"))  # e.g. a save made by ANOTHER backend

    for _ in range(50):                            # wait up to 5 s for the push
        if manager.sent:
            break
        await asyncio.sleep(0.1)
    listener.cancel()

    code, message = manager.sent[0]
    assert code == "ABC123"
    assert message["room"]["host"] == "elzem"
