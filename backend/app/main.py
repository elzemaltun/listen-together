"""Entry point: builds the FastAPI app and wires the layers together."""

import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import rooms, catalogue, ws
from app.services.rooms import RoomService
from app.storage.memory import InMemoryRoomStore
from app.storage.mongo import MongoRoomStore
from app.realtime.connections import ConnectionManager


def create_store() -> InMemoryRoomStore | MongoRoomStore:
    # MONGO_URL set (e.g. in Docker Compose) -> MongoDB; not set -> in memory (tests, quick runs)
    mongo_url = os.environ.get("MONGO_URL")
    if mongo_url:
        return MongoRoomStore(mongo_url)
    return InMemoryRoomStore()


def create_app() -> FastAPI:
    app = FastAPI(title="Listening Rooms")
    app.state.connection_manager = ConnectionManager()
    app.mount("/audio", StaticFiles(directory="audio"), name="audio")

    # Build the layers bottom-up: storage -> service. The API layer reads
    # the service from app.state (see get_room_service in api/rooms.py).
    app.state.room_service = RoomService(create_store())

    app.include_router(rooms.router)
    app.include_router(ws.router)
    app.include_router(catalogue.router)

    @app.get("/")
    def hello() -> dict:
        return {"message": "Listening Rooms backend is running"}

    return app


app = create_app()
