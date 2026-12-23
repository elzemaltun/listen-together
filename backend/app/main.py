"""Entry point: builds the FastAPI app and wires the layers together."""

import os
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import rooms, catalogue, ws
from app.services.rooms import RoomService
from app.storage.memory import InMemoryRoomStore
from app.storage.mongo import MongoRoomStore
from app.realtime.connections import ConnectionManager
from app.realtime.changes import push_room_changes

def create_store(mongo_url: str | None) -> InMemoryRoomStore | MongoRoomStore:
    # MONGO_URL set (e.g. in Docker Compose) -> MongoDB; not set -> in memory (tests, quick runs)
    if mongo_url:
        return MongoRoomStore(mongo_url)
    return InMemoryRoomStore()


def create_app() -> FastAPI:
    mongo_url = os.environ.get("MONGO_URL")
    manager = ConnectionManager()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        #Code before "yield" runs when the server starts; code after it when the server stops
        listener = None
        if mongo_url:
            manager.pushed_by_database = True
            listener = asyncio.create_task(push_room_changes(mongo_url, manager))
        yield
        if listener:
            listener.cancel()

    app = FastAPI(title="Listening Rooms", lifespan=lifespan)
    app.state.connection_manager = manager
    app.mount("/audio", StaticFiles(directory="audio"), name="audio")

    # Build the layers bottom-up: storage -> service. The API layer reads
    # the service from app.state (see get_room_service in api/rooms.py).
    app.state.room_service = RoomService(create_store(mongo_url))

    app.include_router(rooms.router)
    app.include_router(ws.router)
    app.include_router(catalogue.router)

    @app.get("/")
    def hello() -> dict:
        return {"message": "Listening Rooms backend is running"}

    return app


app = create_app()
