"""API layer: turns HTTP requests into calls to the room service.

Each function is one REST endpoint. Its job is only to read the request,
call the service, and translate the result (or error) into an HTTP response.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.models import Room, Playback
from app.services.rooms import RoomNotFound, RoomService, UsernameTaken, TrackNotFound, NoTracksInQueue, NotInRoom
from app.realtime.connections import ConnectionManager

router = APIRouter(prefix="/rooms", tags=["rooms"])


# --- Request and response shapes (FastAPI validates and documents these) ---

class UsernameRequest(BaseModel):
    username: str = Field(min_length=1, max_length=30)


class TrackRequest(BaseModel):
    track_id: str


class TrackEndedRequest(BaseModel):
    track_id: str
    updated_at: float
    

class RoomResponse(BaseModel):
    code: str
    host: str
    participants: list[str]
    queue: list[str]
    playback: Playback
    votes_to_skip: list[str]

    @classmethod
    def from_room(cls, room: Room) -> "RoomResponse":
        return cls(
            code=room.code,
            host=room.host,
            participants=room.participants,
            queue=room.queue,
            playback=room.playback,
            votes_to_skip=room.votes_to_skip
        )


# --- Dependency: gives each endpoint the shared RoomService ---

def get_room_service(request: Request) -> RoomService:
    return request.app.state.room_service


def get_connection_manager(request: Request) -> ConnectionManager:
    return request.app.state.connection_manager

def room_message(room: Room) -> dict:
    return {"type": "room_updated", "room": RoomResponse.from_room(room).model_dump()}

async def notify_room(manager: ConnectionManager, room: Room)-> None:
    if manager.pushed_by_database:
        return # MongoDB mode: the change stream listener pushes it, from every backend
    await manager.broadcast(room.code, room_message(room))


# --- Endpoints ---

@router.post("", status_code=status.HTTP_201_CREATED)
def create_room(body: UsernameRequest, service: RoomService = Depends(get_room_service)) -> RoomResponse:
    room = service.create_room(body.username)
    return RoomResponse.from_room(room)


@router.post("/{code}/join")
async def join_room(
    code: str, 
    body: UsernameRequest,
    service: RoomService = Depends(get_room_service),
    manager: ConnectionManager = Depends(get_connection_manager)
    ) -> RoomResponse:

    try:
        room = service.join_room(code, body.username)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except UsernameTaken:
        raise HTTPException(status.HTTP_409_CONFLICT, "Username already in this room")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)


@router.get("/{code}")
def get_room(code: str, service: RoomService = Depends(get_room_service)) -> RoomResponse:
    try:
        room = service.get_room(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    return RoomResponse.from_room(room)

@router.post("/{code}/queue")
async def add_to_queue(
    code: str, 
    track_id: TrackRequest ,
    service: RoomService = Depends(get_room_service),
    manager: ConnectionManager = Depends(get_connection_manager)
    ) -> RoomResponse:
    try:
        room = service.add_to_queue(code, track_id.track_id)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except TrackNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)

@router.post("/{code}/play")
async def play(code: str, service: RoomService = Depends(get_room_service), manager: ConnectionManager = Depends(get_connection_manager)) -> RoomResponse:
    try:
        room = service.play(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except NoTracksInQueue:
        raise HTTPException(status.HTTP_409_CONFLICT, "No tracks in queue")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)

@router.post("/{code}/pause")
async def pause(code: str, service: RoomService = Depends(get_room_service), manager: ConnectionManager = Depends(get_connection_manager)) -> RoomResponse:
    try:
        room = service.pause(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)

@router.post("/{code}/skip")
async def skip(code: str, service: RoomService = Depends(get_room_service), manager: ConnectionManager = Depends(get_connection_manager)) -> RoomResponse:
    try:
        room = service.skip(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)

@router.post("/{code}/vote-skip")
async def vote_skip(code: str, body: UsernameRequest, service: RoomService = Depends(get_room_service), manager: ConnectionManager = Depends(get_connection_manager)) -> RoomResponse:
    try:
        room = service.vote_skip(code, body.username)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except NotInRoom:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Username not in room")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)


@router.post("/{code}/track-ended")
async def track_ended(code: str, body: TrackEndedRequest, service: RoomService = Depends(get_room_service), manager: ConnectionManager = Depends(get_connection_manager)) -> RoomResponse:
    try:
        room = service.track_ended(code, body.track_id, body.updated_at)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)

@router.delete("/{code}/queue/")
async def remove_from_queue(code: str, track_id: str, service: RoomService = Depends(get_room_service), manager: ConnectionManager = Depends(get_connection_manager)) -> RoomResponse:
    try:
        room = service.remove_from_queue(code, track_id)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except TrackNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")
    await notify_room(manager, room)
    return RoomResponse.from_room(room)