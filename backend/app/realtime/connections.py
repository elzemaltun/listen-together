"""Keeps track of open WebSocket connections, grouped by room code."""

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        # room code -> the open WebSockets of everyone watching that room
        self._rooms: dict[str, list[WebSocket]] = {}
        self.pushed_by_database = False # True in MongoDB mode: updates come from the change stream, not from the endpoints

    async def connect(self, code: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms.setdefault(code, []).append(websocket)

    def disconnect(self, code: str, websocket: WebSocket) -> None:
        connections = self._rooms.get(code, [])
        if websocket in connections:
            connections.remove(websocket)

    async def broadcast(self, code: str, message: dict) -> None:
        for websocket in self._rooms.get(code, []):
            await websocket.send_json(message)
