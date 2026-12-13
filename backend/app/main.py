"""Entry point: builds the FastAPI app and wires the layers together."""

from fastapi import FastAPI

from app.api import rooms, catalogue
from app.services.rooms import RoomService
from app.storage.memory import InMemoryRoomStore


def create_app() -> FastAPI:
    app = FastAPI(title="Listening Rooms")

    # Build the layers bottom-up: storage -> service. The API layer reads
    # the service from app.state (see get_room_service in api/rooms.py).
    app.state.room_service = RoomService(InMemoryRoomStore())

    app.include_router(rooms.router)
    app.include_router(catalogue.router)

    @app.get("/")
    def hello() -> dict:
        return {"message": "Listening Rooms backend is running"}

    return app


app = create_app()
