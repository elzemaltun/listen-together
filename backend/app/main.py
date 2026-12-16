"""Entry point: builds the FastAPI app and wires the layers together."""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import rooms, catalogue, ws
from app.services.rooms import RoomService
from app.storage.memory import InMemoryRoomStore
from app.realtime.connections import ConnectionManager


def create_app() -> FastAPI:
    app = FastAPI(title="Listening Rooms")
    app.state.connection_manager = ConnectionManager()
    app.mount("/audio", StaticFiles(directory="audio"), name="audio")

    # Build the layers bottom-up: storage -> service. The API layer reads
    # the service from app.state (see get_room_service in api/rooms.py).
    app.state.room_service = RoomService(InMemoryRoomStore())

    app.include_router(rooms.router)
    app.include_router(ws.router)
    app.include_router(catalogue.router)

    @app.get("/")
    def hello() -> dict:
        return {"message": "Listening Rooms backend is running"}

    return app


app = create_app()
