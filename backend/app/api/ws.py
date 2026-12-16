"""
Endpoint for WebSocket connections to the server. This is where clients can connect
to receive real-time updates about rooms and playback.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.api.rooms import RoomResponse
from app.services.rooms import RoomNotFound

router = APIRouter()


@router.websocket("/rooms/{code}/ws")
async def room_updates(websocket: WebSocket, code: str) -> None:
    service = websocket.app.state.room_service
    manager = websocket.app.state.connection_manager

    # 1. Refuse the connection if the room does not exist
    try:
        room = service.get_room(code)
    except RoomNotFound:
        await websocket.close()
        return

    # 2. Register this tab and send it the current room
    await manager.connect(room.code, websocket)
    await websocket.send_json(
        {"type": "room_updated", "room": RoomResponse.from_room(room).model_dump()}
    )

    # 3. Keep the connection open until the tab closes
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(room.code, websocket)
